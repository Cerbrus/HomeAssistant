const RAD = Math.PI / 180;
const SVG = "http://www.w3.org/2000/svg";
const SIZE = 27;
const EDGE = 0.6;
const STOPS = [-1, -EDGE, EDGE, 1];
const DRAG_TURN = 0.9;
const TEXT = 14;
const TEXT_SCALE = 0.5 / TEXT;
const CAP_HEIGHT = 0.72;
const FACES = [
  { name: "Front", normal: [0, 1, 0], across: [1, 0, 0], down: [0, 0, -1] },
  { name: "Back", normal: [0, -1, 0], across: [-1, 0, 0], down: [0, 0, -1] },
  { name: "Right", normal: [1, 0, 0], across: [0, -1, 0], down: [0, 0, -1] },
  { name: "Left", normal: [-1, 0, 0], across: [0, 1, 0], down: [0, 0, -1] },
  { name: "Top", normal: [0, 0, 1], across: [1, 0, 0], down: [0, 1, 0] },
];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const make = (name, attributes = {}) => {
  const el = document.createElementNS(SVG, name);
  for (const [key, value] of Object.entries(attributes)) el.setAttribute(key, value);
  return el;
};

export const CUBE_STYLE = `
.orbit-tools .view-cube { position: absolute; inset: auto calc(var(--step) + 26px) 0 auto; width: 92px; height: 92px; display: block; pointer-events: auto; cursor: grab; touch-action: none; overflow: visible; filter: drop-shadow(0 1px 3px rgba(0, 0, 0, 0.35)); }
.view-cube .side { fill: color-mix(in srgb, var(--card-background-color, #fff) 74%, var(--primary-text-color, #000)); stroke: var(--card-background-color, #fff); stroke-width: 1; stroke-linejoin: round; }
.view-cube .shade { fill: #000; pointer-events: none; }
.view-cube text { fill: var(--primary-text-color); font: 600 ${TEXT}px sans-serif; text-anchor: middle; pointer-events: none; user-select: none; }
.view-cube .spot { fill: transparent; cursor: pointer; }
.view-cube .spot:hover { fill: var(--primary-color, #03a9f4); fill-opacity: 0.75; }`;

export class ViewCube {
  constructor({ look, spin, settle }) {
    this.el = make("svg", { class: "view-cube", viewBox: "-46 -46 92 92", "aria-hidden": "true" });
    this.el.addEventListener("pointerdown", (ev) => {
      ev.stopPropagation();
      this.drag = { x: ev.clientX, y: ev.clientY, spot: ev.target.dataset?.view };
      this.el.setPointerCapture(ev.pointerId);
    });
    this.el.addEventListener("pointermove", (ev) => {
      const { drag } = this;
      if (!drag) return;
      const [dx, dy] = [ev.clientX - drag.x, ev.clientY - drag.y];
      if (!drag.active && Math.hypot(dx, dy) < 5) return;
      Object.assign(drag, { active: true, x: ev.clientX, y: ev.clientY });
      spin(-dx * DRAG_TURN, dy * DRAG_TURN);
    });
    this.el.addEventListener("pointerup", () => {
      const { drag } = this;
      this.drag = undefined;
      if (drag?.active) settle();
      else if (drag?.spot) look(...drag.spot.split(" ").map(Number));
    });
    this.el.addEventListener("pointercancel", () => (this.drag = undefined));
  }

  draw({ right, down, ray }) {
    const pose = [...right, ...ray].map((v) => v.toFixed(4)).join(" ");
    if (pose === this.pose) return;
    this.pose = pose;
    const flat = (p) => [dot(p, right) * SIZE, dot(p, down) * SIZE];
    const spots = new Map();
    const parts = [];
    for (const { name, normal, across, down: below } of FACES) {
      const facing = dot(normal, ray);
      if (facing < 0.02) continue;
      const at = (u, v) => flat(normal.map((n, k) => n + across[k] * u + below[k] * v));
      const ring = (u0, u1, v0, v1) => `M${[at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)].map((p) => p.map((n) => n.toFixed(2)).join(" ")).join("L")}Z`;
      const side = ring(-1, 1, -1, 1);
      parts.push(make("path", { class: "side", d: side }), make("path", { class: "shade", d: side, "fill-opacity": normal[2] ? 0 : (0.16 + 0.16 * Math.abs(normal[0])).toFixed(2) }));
      const [ax, ay, bx, by] = [across, below].flatMap(flat).map((v) => v * TEXT_SCALE);
      const [cx, cy] = at(0, 0);
      const text = make("text", { y: (TEXT * CAP_HEIGHT) / 2, transform: `matrix(${[ax, ay, bx, by, cx, cy].map((n) => n.toFixed(4)).join(" ")})` });
      text.textContent = name;
      parts.push(text);
      for (const [i, u] of [-1, 0, 1].entries()) {
        for (const [j, v] of [-1, 0, 1].entries()) {
          const [x, y, z] = normal.map((n, k) => n + across[k] * u + below[k] * v);
          const view = [x, y, Math.max(0, z)].join(" ");
          spots.set(view, (spots.get(view) ?? "") + ring(STOPS[i], STOPS[i + 1], STOPS[j], STOPS[j + 1]));
        }
      }
    }
    parts.push(...[...spots].map(([view, d]) => make("path", { class: "spot", "data-view": view, d })));
    this.el.replaceChildren(...parts);
  }
}

export const towards = (x, y, z) => ({
  heading: x || y ? Math.atan2(x, y) / RAD : undefined,
  tilt: Math.atan2(z, Math.hypot(x, y)) / RAD,
});
