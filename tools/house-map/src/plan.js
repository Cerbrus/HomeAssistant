import { cutsOf, inside, surfaceOf } from "./house.js";

const FACE = 1.5;
const NAMESPACE = "http://www.w3.org/2000/svg";
const PAPER = "var(--fp-skin-bg, var(--card-background-color, #fff))";

export const PLAN_STYLE = `
:host([fill-page]) .fp-wall-neon, :host(:not([fill-page])) .plan-walls { display: none; }
.plan-walls { fill: var(--fp-skin-wall, var(--primary-text-color)); pointer-events: none; }
.plan-still { position: absolute; display: none; pointer-events: none; }
:host([fill-page]:not([orbit])) .plan-zoom[moving] > .plan-still { display: block; }
:host([fill-page]:not([orbit])) .plan-zoom[moving] > .plan-still + svg { opacity: 0; }`;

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
  canvas = Object.assign(document.createElement("canvas"), { className: "plan-still" });
  observer = new MutationObserver(() => this.renew());

  watch(zoom) {
    const svg = zoom?.querySelector(":scope > svg:has(.fp-wall-neon)");
    if (svg === this.svg) return;
    this.observer.disconnect();
    this.canvas.remove();
    this.svg = svg;
    if (!svg) return;
    this.observer.observe(svg, { attributes: true, childList: true, subtree: true, characterData: true });
    if (zoom !== this.zoom) {
      this.zoom = zoom;
      const moving = (on) => ({ target, propertyName }) => target === zoom && propertyName === "transform" && zoom.toggleAttribute("moving", on);
      zoom.addEventListener("transitionrun", moving(true));
      for (const end of ["transitionend", "transitioncancel"]) zoom.addEventListener(end, moving(false));
    }
    this.renew();
  }

  renew() {
    clearTimeout(this.timer);
    this.timer = setTimeout(() => this.draw(), REST);
  }

  async draw() {
    const { svg, zoom, canvas } = this;
    const { offsetWidth: w, offsetHeight: h } = zoom;
    if (!svg?.isConnected || !w || !h) return;
    if (zoom.hasAttribute("moving")) return this.renew();
    const scale = Math.min(devicePixelRatio * SHARPNESS, LONGEST / Math.max(w, h));
    const [width, height] = [w, h].map((size) => Math.round(size * scale));
    const image = await imageOf(svg, width, height);
    if (svg !== this.svg || zoom.hasAttribute("moving")) return;
    Object.assign(canvas, { width, height });
    Object.assign(canvas.style, { left: 0, top: 0, width: `${w}px`, height: `${h}px` });
    canvas.getContext("2d").drawImage(image, 0, 0, width, height);
    if (canvas.nextSibling !== svg) svg.before(canvas);
  }
}
