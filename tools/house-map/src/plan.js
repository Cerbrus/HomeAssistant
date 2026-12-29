import { cutsOf, inside, surfaceOf } from "./house.js";

const FACE = 1.5;
const NAMESPACE = "http://www.w3.org/2000/svg";
const PAPER = "var(--fp-skin-bg, var(--card-background-color, #fff))";

export const PLAN_STYLE = `
:host([fill-page]) .fp-wall-neon, :host(:not([fill-page])) .plan-walls { display: none; }
.plan-walls { fill: var(--fp-skin-wall, var(--primary-text-color)); pointer-events: none; }
.plan-still { position: absolute; display: none; pointer-events: none; }
:host([fill-page]:not([orbit])) .plan-zoom[pictured] > .plan-still { display: block; }
:host([fill-page]:not([orbit])) .plan-zoom[pictured] > .plan-still[empty] { display: none; }
:host([fill-page]:not([orbit])) .plan-zoom[pictured] > .plan-still + svg { opacity: 0; }
:host([fill-page]:not([orbit])) .plan-zoom[moving], :host([fill-page]:not([orbit])) .plan-zoom[moving] .items > * { transition: none; }`;

const ringOf = (points) => `M${points.map((point) => point.map((v) => Math.round(v * 100) / 100).join(" ")).join("L")}Z`;

const wallPath = ({ walls = [], openings = [] }) => walls.flatMap((wall) => {
  const { at, half, solid, windows } = cutsOf(wall, openings);
  const strip = ([from, to], low, high) => ringOf([at(from, low), at(to, low), at(to, high), at(from, high)]);
  return [
    ...solid.map((part) => strip(part, -half, half)),
    ...windows.flatMap((part) => [strip(part, -half, FACE - half), strip(part, half - FACE, half)]),
  ];
}).join("");

const levels = new WeakMap();
const levelOf = (piece) => {
  if (!levels.has(piece)) levels.set(piece, surfaceOf(piece));
  return levels.get(piece);
};

export const indoors = (plan) => ({ ...plan, furniture: (plan.furniture ?? []).filter((piece) => !piece.outside).sort((a, b) => levelOf(a) - levelOf(b)) });

export function drawPlan(root, floor, lineArt) {
  const first = root.querySelector(".plan-zoom .fp-wall-neon");
  if (!first) return;
  const svg = first.ownerSVGElement;
  const walls = svg.querySelector(".plan-walls") ?? document.createElementNS(NAMESPACE, "path");
  walls.setAttribute("class", "plan-walls");
  if (walls.nextSibling !== first) first.before(walls);
  const path = wallPath(floor);
  if (walls.getAttribute("d") !== path) walls.setAttribute("d", path);

  const pieces = new Map((floor.furniture ?? []).map((piece) => [piece.id, piece]));
  for (const group of svg.querySelectorAll(".fp-furniture[data-id]")) {
    const { x, y } = pieces.get(group.dataset.id) ?? {};
    const ground = floor.areas?.find(({ points }) => inside(points, x, y))?.color ?? PAPER;
    for (const shape of group.querySelectorAll("[fill-opacity]")) {
      const share = Number(shape.getAttribute("fill-opacity")) * 100;
      const fill = lineArt ? "" : `color-mix(in srgb, ${shape.getAttribute("fill")} ${share}%, ${ground})`;
      if (shape.dataset.fill === fill) continue;
      shape.dataset.fill = fill;
      Object.assign(shape.style, { fill, fillOpacity: fill && 1 });
    }
  }
}

const LOOK = ["clip-path", "color", "display", "fill", "fill-opacity", "fill-rule", "filter", "mask", "mix-blend-mode", "opacity", "stop-color", "stop-opacity", "stroke", "stroke-dasharray", "stroke-dashoffset", "stroke-linecap", "stroke-linejoin", "stroke-opacity", "stroke-width", "transform", "transform-box", "transform-origin", "vector-effect", "visibility"];
const REST = 300;
const SHARPNESS = 1.5;
const LONGEST = 4096;
const ZOOM_MS = 400;
const SCALES = ["--fp-inv-zoom", "--fp-furniture-inv-zoom"];

const imageOf = async (svg, width, height) => {
  const copy = svg.cloneNode(true);
  const copies = copy.querySelectorAll("*");
  svg.querySelectorAll("*").forEach((el, i) => {
    const style = getComputedStyle(el);
    copies[i].setAttribute("style", LOOK.map((name) => `${name}:${style.getPropertyValue(name)}`).join(";"));
  });
  copy.setAttribute("xmlns", NAMESPACE);
  copy.setAttribute("width", width);
  copy.setAttribute("height", height);
  const url = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(copy)], { type: "image/svg+xml" }));
  const image = new Image(width, height);
  image.src = url;
  try {
    await image.decode();
  } finally {
    URL.revokeObjectURL(url);
  }
  return image;
};

export class PlanStill {
  whole = Object.assign(document.createElement("canvas"), { className: "plan-still" });
  detail = Object.assign(document.createElement("canvas"), { className: "plan-still" });
  observer = new MutationObserver(() => this.renew());

  constructor(settled) {
    this.settled = settled;
  }

  pose() {
    const { style } = this.zoom;
    const items = this.zoom.querySelector(":scope > .items").style;
    const [x, y, scale] = style.transform.match(/-?[\d.]+(?:e-?\d+)?/g).map(Number);
    return { transform: style.transform, x, y, scale, sizes: SCALES.map((name) => items.getPropertyValue(name) * scale) };
  }

  place({ x, y, scale, sizes }) {
    const items = this.zoom.querySelector(":scope > .items").style;
    this.zoom.style.transform = `translate(${x}%, ${y}%) scale(${scale})`;
    SCALES.forEach((name, i) => items.setProperty(name, sizes[i] / scale));
    this.shown = this.pose();
  }

  follow() {
    const pose = this.pose();
    if (this.flight) {
      if (pose.transform !== this.shown.transform) this.fly(this.shown, pose);
      return;
    }
    const from = this.rest;
    this.rest = pose;
    const gliding = this.whole.isConnected && this.zoom.getAnimations().some(({ transitionProperty }) => transitionProperty === "transform");
    if (from.transform === pose.transform) return;
    if (gliding) return this.fly(from, pose);
    this.detail.toggleAttribute("empty", true);
    this.land();
  }

  land() {
    const zoomed = this.rest.scale > 1;
    this.zoom.toggleAttribute("pictured", zoomed && this.whole.isConnected);
    if (zoomed) this.sharpen();
  }

  fly(from, to) {
    this.rest = to;
    this.detail.toggleAttribute("empty", true);
    for (const name of ["moving", "pictured"]) this.zoom.toggleAttribute(name, true);
    this.flight = { from, to, start: performance.now() };
    this.place(from);
    cancelAnimationFrame(this.frame);
    this.frame = requestAnimationFrame(() => this.step());
  }

  step() {
    const { from, to, start } = this.flight;
    const left = Math.max(0, 1 - (performance.now() - start) / ZOOM_MS);
    const mix = (a, b) => b + (a - b) * left ** 3;
    if (!left && this.shown.scale === to.scale && this.shown.x === to.x && this.shown.y === to.y) {
      this.flight = undefined;
      this.zoom.toggleAttribute("moving", false);
      this.land();
      this.settled(this.zoom);
      return;
    }
    this.place({ x: mix(from.x, to.x), y: mix(from.y, to.y), scale: mix(from.scale, to.scale), sizes: from.sizes.map((size, i) => mix(size, to.sizes[i])) });
    this.frame = requestAnimationFrame(() => this.step());
  }

  watch(zoom) {
    const svg = zoom?.querySelector(":scope > svg:has(.fp-wall-neon)");
    if (svg === this.svg) return svg && this.follow();
    this.observer.disconnect();
    this.whole.remove();
    this.detail.remove();
    this.detail.toggleAttribute("empty", true);
    this.svg = svg;
    if (!svg) return;
    this.observer.observe(svg, { attributes: true, childList: true, subtree: true, characterData: true });
    if (zoom !== this.zoom) {
      this.zoom = zoom;
      this.flight = undefined;
      this.rest = this.pose();
    }
    this.renew();
  }

  renew() {
    clearTimeout(this.timer);
    this.timer = setTimeout(() => this.draw(), REST);
  }

  async draw() {
    const { svg, zoom, whole, detail } = this;
    const { offsetWidth: w, offsetHeight: h } = zoom;
    if (!svg?.isConnected || !w || !h) return;
    if (this.flight) return this.renew();
    const scale = Math.min(devicePixelRatio * SHARPNESS, LONGEST / Math.max(w, h));
    await this.paint(whole, [0, 0, w, h], scale);
    if (svg !== this.svg || this.flight) return;
    if (detail.nextSibling !== svg) svg.before(whole, detail);
    this.land();
  }

  async sharpen() {
    const { zoom, rest } = this;
    const plan = zoom.getBoundingClientRect();
    const stage = zoom.closest(".stage").getBoundingClientRect();
    const [left, top] = [Math.max(stage.left, plan.left), Math.max(stage.top, plan.top)];
    const [right, bottom] = [Math.min(stage.right, plan.right), Math.min(stage.bottom, plan.bottom)];
    if (right <= left || bottom <= top) return;
    const box = [left - plan.left, top - plan.top, right - left, bottom - top].map((size) => size / rest.scale);
    const done = await this.paint(this.detail, box, rest.scale * devicePixelRatio);
    if (done && !this.flight && this.rest === rest) this.detail.toggleAttribute("empty", false);
  }

  async paint(canvas, [x, y, w, h], scale) {
    const { svg, zoom } = this;
    const image = await imageOf(svg, zoom.offsetWidth * scale, zoom.offsetHeight * scale);
    if (svg !== this.svg || this.flight) return false;
    Object.assign(canvas, { width: Math.round(w * scale), height: Math.round(h * scale) });
    Object.assign(canvas.style, { left: `${x}px`, top: `${y}px`, width: `${w}px`, height: `${h}px` });
    canvas.getContext("2d").drawImage(image, -x * scale, -y * scale, image.width, image.height);
    return true;
  }
}
