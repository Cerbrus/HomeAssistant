import { cutsOf, inside, surfaceOf } from "./house.js";

const FACE = 1.5;
const NAMESPACE = "http://www.w3.org/2000/svg";
const PAPER = "var(--fp-skin-bg, var(--card-background-color, #fff))";

export const PLAN_STYLE = `
:host([fill-page]) .fp-wall-neon, :host(:not([fill-page])) .plan-walls { display: none; }
.plan-walls { fill: var(--fp-skin-wall, var(--primary-text-color)); pointer-events: none; }`;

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
