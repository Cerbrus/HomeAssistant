import MODELS from "../build/models.json";
import { HANGING, SHADOWLESS, BRICK_COURSE, DETAILS, SLAT, Sketch, TILE_SIZE, rgb, textured } from "./sketch.js";
import { cornerOf, pierTop, sectionOf, solidsOf, stackSolids, stackTop } from "./section.js";

const RAD = Math.PI / 180;
const WALL = "#dcdddb";
const CUT = textured(rgb("#b9bab8"), "cut");
const BRICK = textured(rgb("#96604c"), "brick");
const brickOf = ({ brick }) => (brick ? textured(rgb(brick), "brick") : BRICK);
const COLUMN = 7;
const COLUMN_GRIP = 0.3;
const TILE = { even: "#b8613f", odd: "#ae5a3a", ridge: "#9a4e33" };
const SEE_THROUGH = 0.35;
const FINISH_OPACITY = 0.65;
const WALL_SIDES = ["right", "end", "left", "start"];
const STOREY_OVERLAP = 0.3;
const CORNER_TUCK = 0.2;
const ROOF_GRIP = 6;
const SLIT_DEPTH = 4;
const GROOVE = 0.6;
const HOLE_OVERLAP = 0.1;
const NICHE_PANEL = 0.1;
const DOOR_STEPS = 4;
const BORDER_GRIP = 1;
const ARCH = { bricks: 13, tall: 21, bearing: 8, splay: 5, joint: 0.08, mortar: 0.2, relief: 0.4, tint: 0.12 };
const ROUND_ERROR = 0.05;
const RAMP_STEPS = 10;
export const RAMP = 125;
export const LAMP_LIMIT = 26;
const CASING = 5;
const SHUTTER = "#eceded";
const SHUTTER_BAR = 4.7;
const CASING_DEPTH = 5.6;
const LEVER = { level: 105, inset: 6, reach: 12.5 };
const IDLE = new Set(["off", "unavailable", "unknown", "idle", "closed", "not_home"]);

export const activity = (entity) => entity?.attributes.hvac_action ?? entity?.state;

export const running = (entity) => entity !== undefined && !IDLE.has(activity(entity));

export const inside = (points, x, y) => points.reduce((odd, p, i) => {
  const q = points[(i + 1) % points.length];
  return p.y > y !== q.y > y && x < ((q.x - p.x) * (y - p.y)) / (q.y - p.y) + p.x ? !odd : odd;
}, false);

const circle = (r, scale = 1) => {
  const half = Math.max(4, Math.min(14, Math.ceil(Math.PI / 2 / Math.acos(1 - Math.min(ROUND_ERROR / (r * scale), 1)))));
  return Array.from({ length: 2 * half }, (_, i) => [r + r * Math.cos((i * Math.PI) / half), r + r * Math.sin((i * Math.PI) / half)]);
};

const ROUNDING = [0, 0.55, 1];
const FOLD_STEP = 7;

const wrinkles = (x, y) => 0.5 * Math.sin(x * 0.085 + 1.8 * Math.sin(y * 0.045)) + 0.35 * Math.sin(y * 0.11 + 2.1 * Math.sin(x * 0.05 + 1)) + 0.15 * Math.sin((x - y) * 0.21 + 0.6);

function cushion({ soft, round, bulge = 0, folds = 0, lean = [0, 0] }, at) {
  const half = soft.map((size) => size / 2);
  const curve = round.map((size, k) => Math.min(size, half[k]));
  const inner = half.map((size, k) => size - curve[k]);
  const stops = half.map((size, k) => {
    const corner = ROUNDING.map((part) => size - curve[k] * part);
    const parts = folds ? Math.max(1, Math.ceil((2 * inner[k]) / FOLD_STEP)) : 1;
    const middle = Array.from({ length: parts - 1 }, (_, i) => -inner[k] + (2 * inner[k] * (i + 1)) / parts);
    return [...new Set([...corner.map((v) => -v), ...middle, ...corner.reverse()])];
  });
  const points = [];
  const known = new Map();
  const point = (spot) => {
    const key = spot.map((v) => v.toFixed(3)).join(" ");
    if (known.has(key)) return known.get(key);
    const core = spot.map((v, k) => Math.max(-inner[k], Math.min(inner[k], v)));
    const out = spot.map((v, k) => (v - core[k]) / curve[k]);
    const long = Math.hypot(...out);
    const [x, y, z] = core.map((v, k) => v + (curve[k] * out[k]) / long);
    const crease = folds * wrinkles(x + at[0], y + at[1]);
    const side = [x, y].map((v, k) => (Math.abs(v) / half[k]) ** 8 * Math.sign(v) * crease);
    const swell = (bulge * (1 - (x / half[0]) ** 2) * (1 - (y / half[1]) ** 2) + (z > 0 ? crease : 0)) * (z / half[2]);
    const share = z / soft[2] + 0.5;
    points.push([x + side[0] + lean[0] * share, y + side[1] + lean[1] * share, z + swell].map((v, k) => v + at[k] + half[k]));
    known.set(key, points.length - 1);
    return points.length - 1;
  };
  const quads = [0, 1, 2].flatMap((axis) => [-1, 1].flatMap((side) => {
    const [u, v] = [(axis + 1) % 3, (axis + 2) % 3];
    const corner = (i, j) => point([0, 1, 2].map((k) => (k === axis ? side * half[k] : k === u ? stops[u][i] : stops[v][j])));
    return stops[u].slice(1).flatMap((_, i) => stops[v].slice(1).map((__, j) => {
      const quad = [corner(i, j), corner(i + 1, j), corner(i + 1, j + 1), corner(i, j + 1)];
      return side > 0 ? quad : quad.reverse();
    }));
  }));
  return { points, quads, drift: lean.map((v) => v / soft[2]) };
}

const TOUCHING = 0.02;

const boxAround = (at, size) => {
  const far = at.map((v, k) => v + size[k]);
  return (spot) => spot.every((v, k) => v >= at[k] - 1e-6 && v <= far[k] + 1e-6);
};

const cushionAround = (at, { soft, round, folds = 0 }) => {
  const half = soft.map((size) => size / 2);
  const curve = round.map((size, k) => Math.min(size, half[k]));
  const most = 1 - (folds + 0.2) / Math.min(...curve);
  return (spot) => Math.hypot(...spot.map((v, k) => Math.max(0, Math.abs(v - at[k] - half[k]) - half[k] + curve[k]) / curve[k])) <= most;
};

function bury(parts) {
  const covers = parts.filter(({ around }) => around);
  for (const part of parts) {
    if (part.concave || part.hidden) continue;
    const others = covers.filter((other) => other !== part);
    const covered = (corners) => others.some(({ around }) => corners.every(around));
    if (part.quads) {
      part.buried = part.quads.map((quad) => covered(quad.map((k) => part.points[k])));
      continue;
    }
    const { bottom, top } = part;
    const centre = mean([...bottom, ...top]);
    const touched = (corners) => {
      const out = mean(corners).map((v, k) => v - centre[k]);
      const long = Math.hypot(...out) || 1;
      return covered(corners.map((corner) => corner.map((v, k) => v + (TOUCHING * out[k]) / long)));
    };
    part.sides = bottom.map((p, i) => {
      const next = (i + 1) % bottom.length;
      return part.plain || touched([p, bottom[next], top[next], top[i]]) ? null : undefined;
    });
    part.open = touched(top);
    part.back &&= !touched(bottom);
  }
  return parts;
}

const mean = (points) => points[0].map((_, k) => points.reduce((sum, p) => sum + p[k], 0) / points.length);

const known = new WeakMap();
const partsOf = (model, scale, narrowing) => {
  if (narrowing) return bury(modelParts(model, scale, narrowing));
  if (!known.has(model)) known.set(model, new Map());
  const sizes = known.get(model);
  if (!sizes.has(scale)) sizes.set(scale, bury(modelParts(model, scale)));
  return sizes.get(scale);
};

function modelParts(model, scale, narrowing = 1) {
  const parts = [];
  const add = (part, offset) => {
    if (part.repeat) {
      for (let i = 0; i < part.repeat; i++) add(part.part, offset.map((v, k) => v + i * part.step[k]));
      return;
    }
    const { taper = narrowing, lean = [0, 0] } = part;
    const at = (part.position ?? [0, 0, 0]).map((v, k) => v + offset[k]);
    if (part.soft) {
      parts.push({ texture: part.texture, color: part.color, around: part.lean ? undefined : cushionAround(at, part), ...cushion(part, at) });
      return;
    }
    const upright = part.profile ?? (part.disc && circle(part.disc, scale).map((p) => p.map((v) => v - part.disc)));
    const flat = upright ? upright.map(([x, z]) => [x + at[0], z + at[2]])
      : (part.box ? [[0, 0], [part.box[0], 0], [part.box[0], part.box[1]], [0, part.box[1]]]
        : part.cylinder ? circle(part.cylinder.radius, scale) : part.extrude.polygon).map(([x, y]) => [x + at[0], y + at[1]]);
    const centre = [0, 1].map((k) => flat.reduce((sum, p) => sum + p[k], 0) / flat.length);
    const far = flat.map((p) => p.map((v, k) => centre[k] + (v - centre[k]) * taper + lean[k]));
    const [from, to] = upright ? part.y : [at[2], at[2] + (part.box?.[2] ?? part.cylinder?.height ?? part.extrude.height)];
    const place = (level) => ([u, v]) => (upright ? [u, level, v] : [u, v, level]);
    const alpha = part.hidden ? 0 : part.alpha ?? (part.material === "glass" ? 0.3 : 1);
    const around = part.box && alpha === 1 && taper === 1 && !part.lean ? boxAround(at, part.box) : undefined;
    parts.push({ texture: part.texture, row: part.row, grain: part.grain, lining: part.lining, mirror: part.mirror, bottom: flat.map(place(from)), top: far.map(place(to)), alpha, around, color: part.color, concave: part.concave, hidden: part.hidden, plain: part.plain, glow: part.glow, moves: part.moves, back: Boolean(upright) && !part.plain });
  };
  model.parts.forEach((part) => add(part, [0, 0, 0]));
  return parts;
}

export function surfaceOf({ type, elevation, height3d = 0 }) {
  const low = elevation?.from ?? 0;
  const model = MODELS[type];
  if (!model) return low + height3d;
  const [{ level }] = modelParts(model, 1).map(({ points, bottom, top }) => {
    const corners = points ?? [...bottom, ...top];
    const [wide, deep] = [0, 1].map((k) => Math.max(...corners.map((p) => p[k])) - Math.min(...corners.map((p) => p[k])));
    return { spread: Math.round(wide * deep), level: Math.max(...corners.map(([, , z]) => z)) };
  }).sort((a, b) => b.spread - a.spread || b.level - a.level);
  return low + (level * (height3d || model.size.height)) / model.size.height;
}

const slab = (a, b, half) => {
  const long = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
  const n = [(-(b[1] - a[1]) / long) * half, ((b[0] - a[0]) / long) * half];
  return [[a[0] + n[0], a[1] + n[1]], [b[0] + n[0], b[1] + n[1]], [b[0] - n[0], b[1] - n[1]], [a[0] - n[0], a[1] - n[1]]];
};

const placeIn = ({ x, y, angle = 0, offset = 0 }) => {
  const [c, s] = [Math.cos(angle * RAD), Math.sin(angle * RAD)];
  return (d, shift = 0) => [x + d * c - (offset + shift) * s, y + d * s + (offset + shift) * c];
};

function doorOf(opening, wallHeight) {
  const { id, swing, slide, leaf, lever, closet, length } = opening;
  const at = placeIn(opening);
  const { z0, z1 } = span(opening, wallHeight);
  const half = length / 2;
  const area = [-half, half].flatMap((d, i) => (i ? [z1, z0] : [z0, z1]).map((z) => [...at(d), z]));
  if (!swing) return { id, area, at: at(0), slide: at(slide).map((v, k) => v - at(0)[k]) };
  const { hinge, side, turn = 90 } = swing;
  const handle = leaf ? [...at(leaf.handle * (half - 15)), 108] : lever && [...at(-hinge * (half - CASING - LEVER.inset - LEVER.reach / 2)), LEVER.level];
  const front = closet && at(0, side).map((v, k) => v - at(0)[k]);
  return { id, area, handle, front, at: at(hinge * (half - CASING), side * 2), turn: -hinge * side * turn };
}

function doorFrom({ door: id, x, y, w, angle = 0, elevation: { from }, height3d, swing: { at, turn, handle } }) {
  const along = placeIn({ x, y, angle });
  const area = [-w / 2, w / 2].flatMap((d, i) => (i ? [from + height3d, from] : [from, from + height3d]).map((z) => [...along(d), z]));
  return { id, area, handle, at, turn };
}

const doorsOf = (config) => storeysOf(config).flatMap(({ openings = [], furniture = [], base }, storey) => [
  ...openings.filter(({ swing, slide }) => swing || slide).map((opening) => doorOf(opening, config.wallHeight)),
  ...furniture.filter(({ swing }) => swing).map(doorFrom),
].map(({ handle, area, ...door }) => ({ ...door, storey, handle: handle && [handle[0], handle[1], base + handle[2]], area: area.map(([x, y, z]) => [x, y, base + z]) })));

function knob(sketch, at, middle, level, r, near, far, colour) {
  const ring = (depth) => circle(r).map(([u, v]) => [...at(middle + u - r, depth), level + v - r]);
  sketch.solid(ring(near), ring(far), colour);
}

function buildLevers(sketch, { lever, closet, length, swing: { hinge, side: front } }, at) {
  const colour = rgb(lever);
  const { level, inset, reach } = LEVER;
  const grip = -hinge * (length / 2 - CASING - inset);
  const bar = (from, to, low, high, near, far) => sketch.prism([at(from, near), at(to, near), at(to, far), at(from, far)], low, high, colour);
  sketch.over(() => {
    for (const side of closet ? [front] : [-1, 1]) {
      knob(sketch, at, grip, level, 2.6, side * 2, side * 2.9, colour);
      bar(grip - 1, grip + 1, level - 1, level + 1, side * 2.9, side * 5.2);
      bar(grip - hinge, grip + hinge * reach, level - 1, level + 1, side * 5.2, side * 6.8);
    }
  });
}

function buildLeaf(sketch, { leaf, length }, limb, at, z0, z1) {
  const { outside, inside, frame, out, glass, panels, handle, knob: rounded } = leaf;
  const half = length / 2;
  const bar = (from, to, low, high, near, far, colour, shade = 1) => sketch.prism([at(from, out * near), at(to, out * near), at(to, out * far), at(from, out * far)], low, high, rgb(colour).map((v) => v * shade));
  sketch.swinging(0, () => {
    bar(-half, CASING - half, z0, z1, -4, 4, frame);
    bar(half - CASING, half, z0, z1, -4, 4, frame);
    bar(CASING - half, half - CASING, z1 - CASING, z1, -4, 4, frame);
  });
  const round = (middle, level, r, near, far, colour) => knob(sketch, at, middle, level, r, out * near, out * far, rgb(colour));
  const [left, right, top] = [5.4 - half, half - 5.4, z1 - 5.4];
  const { low, high, panes } = glass;
  const stiles = [left, ...panes.flat(), right];
  for (const [near, far, colour] of [[0, 2.5, outside], [-2.5, 0, inside]]) {
    bar(left, right, z0 + 1, low, near, far, colour);
    bar(left, right, high, top, near, far, colour);
    for (let i = 0; i < stiles.length; i += 2) bar(stiles[i], stiles[i + 1], low, high, near, far, colour);
    const [face, rim] = near < 0 ? [[-3.3, -2.5], [-2.8, -2.5]] : [[2.5, 3.3], [2.5, 2.8]];
    const tall = (low - z0 - 20) / panels;
    const raised = (from, to, bottom, up) => {
      bar(from - 0.8, to + 0.8, bottom - 0.8, up + 0.8, ...rim, colour, GROOVE);
      bar(from, to, bottom, up, ...face, colour);
    };
    for (let i = 0; i < panels; i++) raised(left + 9, right - 9, z0 + 11 + i * tall, z0 + 9.5 + (i + 1) * tall);
    if (glass.between) raised(...glass.between, low, high);
    const grip = handle > 0 ? right - 5 : left + 5;
    sketch.swinging(limb && limb + 0.5, () => sketch.over(() => {
      if (rounded && near === 0) {
        bar(grip - 1.8, grip + 1.8, 93, 117.6, 2.5, 3.6, "#dcd8ce");
        for (const level of [93, 117.6]) round(grip, level, 1.8, 2.5, 3.6, "#dcd8ce");
        round(grip, 97.5, 1.4, 3.6, 4.4, "#b3afa5");
        round(grip - handle * 1.6, 107, 1.6, 3.6, 6.5, "#b3afa5");
        round(grip - handle * 1.6, 107, 3.3, 6.5, 9, "#e6e2d9");
        return;
      }
      bar(grip - 1.5, grip + 1.5, 98, 116, ...(near < 0 ? [-4, -2.5] : [2.5, 4]), "#c3c8cd");
      bar(Math.min(grip, grip - handle * 12), Math.max(grip, grip - handle * 12), 108, 110, ...(near < 0 ? [-7, -5.5] : [5.5, 7]), "#c3c8cd");
    }));
  }
  for (const [from, to] of panes) sketch.pane(at(from), at(to), low, high, rgb("#a9cdf0"), 0.35, glass.patterned ? sketch.rippled : sketch.clear);
}

function buildOpening(sketch, opening, height, states, { limb = 0, solid = false, cuts = [] }) {
  if (opening.type === "passage") return;
  const { shutterOffset = 0 } = opening;
  const at = placeIn(opening);
  const cased = opening.swing && !opening.leaf;
  const half = opening.length / 2 - (cased ? CASING : 0);
  const { z0, z1: top } = span(opening, height);
  const z1 = cased ? top - CASING : top;
  sketch.pick("opening", opening, () => sketch.prism(slab(at(-half), at(half), 6), z0, z1, [0, 0, 0], 0, false));
  const strips = (from, to, draw) => {
    const stops = [from, ...cuts.filter((cut) => cut > from && cut < to), to];
    for (const [i, stop] of stops.slice(1).entries()) draw(stops[i], stop, stops.length === 2);
  };
  if (cased) {
    const { depth = CASING_DEPTH } = opening.swing;
    const frame = rgb(opening.inactiveColor);
    for (const side of [-1, 1]) sketch.prism(slab(at(side * half), at(side * (half + CASING)), depth), z0, top, frame);
    strips(-half, half, (from, to, lines) => sketch.prism(slab(at(from), at(to), depth), z1, top, frame, 1, lines));
  }
  const first = sketch.order;
  sketch.order += SILL_LAYER;
  for (const { width, depth, shift, low, tall, color, texture } of opening.sills ?? []) {
    const [bottom, top] = [low, low + tall].map((z) => slab(at(-width / 2, shift), at(width / 2, shift), depth / 2).map((p) => [...p, z]));
    sketch.solid(bottom, top, textured(rgb(color), texture, GRAINED.has(texture) ? grainOf(bottom, top) : 0));
  }
  sketch.order = first;
  const cover = states[opening.shutterEntity];
  const position = cover ? cover.attributes.current_position ?? (cover.state === "closed" ? 0 : 100) : 0;
  const tone = position > 0 ? [...rgb(opening.shutterActiveColor ?? opening.activeColor ?? "#4fc3f7"), 1] : undefined;
  sketch.swinging(opening.swing ? limb : limb && limb + 0.5, () => {
    if (opening.leaf) buildLeaf(sketch, opening, limb, at, z0, z1);
    else if (opening.panes) {
      const { rows = 1, columns = 1, bar = 9 } = opening.panes;
      const { stile = 12, foot = stile } = opening.panes;
      const colour = rgb(opening.inactiveColor ?? "#cfd4da");
      const wide = (2 * half - 2 * stile - (columns - 1) * bar) / columns;
      const tall = (z1 - z0 - stile - foot - (rows - 1) * bar) / rows;
      sketch.prism(slab(at(-half), at(-half + stile), 2), z0, z1, colour);
      sketch.prism(slab(at(half - stile), at(half), 2), z0, z1, colour);
      for (let row = foot ? 0 : 1; row <= rows; row++) {
        const low = row ? z0 + foot + row * tall + (row - 1) * bar : z0;
        sketch.prism(slab(at(-half + stile), at(half - stile), 2), low, low + (row ? (row < rows ? bar : stile) : foot), colour);
      }
      for (let column = 0; column < columns; column++) {
        const left = -half + stile + column * (wide + bar);
        for (let row = 0; row < rows; row++) {
          const low = z0 + foot + row * (tall + bar);
          sketch.pane(at(left), at(left + wide), low, low + tall, rgb("#a9cdf0"), 0.22);
          if (column) sketch.prism(slab(at(left - bar), at(left), 2), low, low + tall, colour);
        }
      }
    } else if (opening.type === "window" || opening.motion === "slide") {
      const frame = rgb(opening.inactiveColor ?? "#dfe9f3");
      const bar = opening.frame ?? 4;
      sketch.prism(slab(at(-half), at(-half + bar), 3), z0, z1, frame);
      sketch.prism(slab(at(half - bar), at(half), 3), z0, z1, frame);
      if (opening.motion === "slide") sketch.prism(slab(at(-bar / 2), at(bar / 2), 3), z0, z1, frame);
      sketch.prism(slab(at(-half + bar), at(half - bar), 3), z0, z0 + bar, frame);
      sketch.toned(tone, () => sketch.prism(slab(at(-half + bar), at(half - bar), 3), z1 - bar, z1, frame));
      const glass = (low, high, texture) => sketch.pane(at(-half + bar), at(half - bar), low, high, textured(rgb("#a9cdf0"), texture), 0.22, texture ? sketch.rippled : sketch.clear);
      const covered = z0 + bar + (opening.foil ?? 0);
      if (opening.foil) glass(z0 + bar, covered, "frosted");
      glass(covered, z1 - bar, opening.hammered && "hammered");
    } else {
      strips(-half, half, (from, to, lines) => sketch.prism(slab(at(from), at(to), 2), z0, z1, rgb(opening.inactiveColor ?? "#cfd4da"), solid ? 1 : 0.55, lines));
    }
  });
  if (opening.lever) sketch.swinging(limb + 0.5, () => buildLevers(sketch, opening, at));
  if (cover && position < 100) {
    const low = z1 - ((z1 - z0) * (100 - position)) / 100;
    const slats = Math.min(low + SHUTTER_BAR, z1);
    const phase = Math.floor((((slats + sketch.base) / SLAT) % 1) * DETAILS);
    const curtain = (from, to, texture, detail) => sketch.prism(slab(at(-half, shutterOffset), at(half, shutterOffset), 1.5), from, to, textured(rgb(SHUTTER), texture, detail), solid ? 1 : 0.92);
    sketch.toned(tone, () => {
      curtain(low, slats);
      if (slats < z1) curtain(slats, z1, "shutter", phase);
    });
  }
}

export function span(opening, height) {
  const z0 = opening.type === "window" ? height * (opening.sill ?? 0.35) : 0;
  const top = opening.openingHeight ?? (opening.type === "window" ? height * 0.85 - z0 : Math.min(210, height * 0.85));
  return { z0, z1: Math.min(height, z0 + top) };
}

function trace(wall) {
  const long = Math.hypot(wall.x2 - wall.x1, wall.y2 - wall.y1);
  const u = [(wall.x2 - wall.x1) / (long || 1), (wall.y2 - wall.y1) / (long || 1)];
  const half = (wall.thickness ?? 8) / 2;
  return {
    long, u, half,
    at: (d, out = 0) => [wall.x1 + u[0] * d - u[1] * out, wall.y1 + u[1] * d + u[0] * out],
    reach: (value) => (value - (u[0] ? wall.x1 : wall.y1)) / (u[0] || u[1]),
  };
}

function coveOf(wall) {
  const { half, at, reach } = trace(wall);
  const { from, to, depth } = wall.cove;
  return [[from, half], [to, half], [to, half + depth], [from, half + depth]].map(([along, out]) => at(reach(along), out));
}

function buildShelves(sketch, wall) {
  for (const { x, y, low, tall, color } of wall.shelves ?? []) {
    const middle = (y[0] + y[1]) / 2;
    sketch.prism(slab([x[0], middle], [x[1], middle], (y[1] - y[0]) / 2), low, low + tall, rgb(color));
  }
}

function nicheOf(wall) {
  if (!wall.niche) return [];
  const { reach } = trace(wall);
  const { side, from, to, low, tall, depth, hole, proud, color } = wall.niche;
  return [{ from: reach(from), to: reach(to), z0: low, z1: low + tall, side: side === "left" ? -1 : 1, depth, hole, proud, color }];
}

function buildNiche(sketch, wall, cuts = []) {
  const { half, at } = trace(wall);
  for (const { from, to, z0, z1, side, depth, proud, color } of nicheOf(wall)) {
    const front = half + proud;
    const back = front - depth - NICHE_PANEL;
    const panel = (a, b, outer, low, high) => sketch.prism([[a, outer], [b, outer], [b, back], [a, back]].map(([d, out]) => at(d, side * out)), low, high, rgb(color), 1, !cuts.length);
    const stops = [from, ...cuts.filter((cut) => cut > from && cut < to), to];
    for (const [i, stop] of stops.slice(1).entries()) {
      panel(stops[i], stop, front, z0, z0 + NICHE_PANEL);
      panel(stops[i], stop, front, z1 - NICHE_PANEL, z1);
      panel(stops[i], stop, back + NICHE_PANEL, z0, z1);
    }
    panel(from, from + NICHE_PANEL, front, z0, z1);
    panel(to - NICHE_PANEL, to, front, z0, z1);
  }
}

function buildLights(sketch, wall) {
  const { half, at, reach } = trace(wall);
  const { lights, depth, low } = wall.cove;
  for (const light of lights) {
    const [x, y] = at(reach(light), half + depth / 2);
    sketch.prism(circle(4).map(([a, b]) => [x + a - 4, y + b - 4]), low - 0.4, low, rgb("#f7f2e2"));
  }
}

function finishesOf(wall) {
  const { long, u, half, at, reach } = trace(wall);
  return (wall.finishes ?? []).map(({ side, color, from, to, top = Infinity, texture, seam, course = BRICK_COURSE }) => {
    const index = WALL_SIDES.indexOf(side);
    const ends = [from === undefined ? -Infinity : reach(from), to === undefined ? Infinity : reach(to)].sort((p, q) => p - q);
    const joint = seam === undefined ? 0 : at(reach(seam), index ? -half : half).reduce((sum, v) => sum + v);
    const face = index % 2 ? [index === 1 ? long + half : -half].flatMap((d) => [[d, -half], [d, half]])
      : [Math.max(ends[0], -half), Math.min(ends[1], long + half)].map((d) => [d, index ? -half : half]);
    const outward = [[-u[1], u[0]], u, [u[1], -u[0]], u.map((v) => -v)][index];
    return { side: index, ends, top, outward, face: face.map(([d, out]) => at(d, out)), colour: textured(rgb(color), texture, (Math.round(joint) % TILE_SIZE) + Math.round((course - BRICK_COURSE) * 10)) };
  });
}

function columnsOf(wall) {
  const { half, at, reach } = trace(wall);
  return (wall.columns ?? []).map(({ side, from, to }) => {
    const out = side === "right" ? 1 : -1;
    const [a, b] = [reach(from), reach(to)];
    const [[x1, y1], [x2, y2]] = [at(a + COLUMN / 2, out * (half + COLUMN / 2)), at(b - COLUMN / 2, out * (half + COLUMN / 2))];
    const ring = [at(a, out * (half - COLUMN_GRIP)), at(b, out * (half - COLUMN_GRIP)), at(b, out * (half + COLUMN)), at(a, out * (half + COLUMN))];
    return { ring, x1, y1, x2, y2, thickness: COLUMN };
  });
}

function holesIn(wall, openings, height) {
  const { long, u, half } = trace(wall);
  return openings
    .map((o) => {
      const along = (o.x - wall.x1) * u[0] + (o.y - wall.y1) * u[1];
      const off = Math.abs((o.x - wall.x1) * u[1] - (o.y - wall.y1) * u[0]);
      const parallel = Math.abs(Math.sin((o.angle ?? 0) * RAD - Math.atan2(u[1], u[0]))) < 0.26;
      return { opening: o, from: along - o.length / 2, to: along + o.length / 2, hit: parallel && off < half + 6, ...span(o, height) };
    })
    .filter((h) => h.hit && h.to > 0 && h.from < long)
    .sort((p, q) => p.from - q.from);
}

export function cutsOf(wall, openings) {
  const { long, half, at } = trace(wall);
  const holes = holesIn(wall, openings, 0);
  const ends = [-half, ...holes.flatMap(({ from, to }) => [from, to]), long + half];
  const solid = Array.from({ length: holes.length + 1 }, (_, i) => ends.slice(2 * i, 2 * i + 2)).filter(([from, to]) => to > from);
  return { at, half, solid, windows: holes.filter(({ opening }) => opening.type === "window").map(({ from, to }) => [from, to]) };
}

const SLICE_STEP = 12;
const COURSE_SLICES = 4;
const LIP = 3;
const steps = (long) => Array.from({ length: Math.floor(long / SLICE_STEP) }, (_, i) => (i + 1) * SLICE_STEP);

const crown = ({ eave, ridge, from, to }) => {
  const middle = (from + to) / 2;
  const slope = (ridge - eave) / (middle - from);
  return { middle, slope, at: (y) => ridge - Math.abs(y - middle) * slope };
};

function outlineHoles(sketch, wall, holes) {
  const { u, half, at } = trace(wall);
  for (const hole of holes) {
    const [a, b, c, d] = slab(at(hole.from), at(hole.to), half);
    for (const [p, q, side] of [[a, b, 1], [d, c, -1]]) {
      const normal = [-u[1] * side, u[0] * side, 0];
      const line = (from, to) => sketch.edge(from, to, normal, [0, 0, 0]);
      line([...p, hole.z0], [...p, hole.z1]);
      line([...q, hole.z0], [...q, hole.z1]);
      line([...p, hole.z1], [...q, hole.z1]);
      if (hole.z0 > 0) line([...p, hole.z0], [...q, hole.z0]);
    }
  }
}

const bordering = (borders, ...points) => borders.some(({ normal: [x, y], reach }) => points.every((p) => Math.abs(p[0] * x + p[1] * y - reach) < BORDER_GRIP));

const CORNER_LAYER = 100;
const STACK_LAYER = 1000;
const SILL_LAYER = CORNER_LAYER + 2;
const SILL_COVER = 0.1;
const clip = (ring, inside) => ring.flatMap((p, i) => {
  const q = ring[(i + 1) % ring.length];
  const [a, b] = [inside(p), inside(q)];
  return [...(a >= 0 ? [p] : []), ...(a * b < 0 ? [p.map((v, k) => v + ((q[k] - v) * a) / (a - b))] : [])];
});
const normalOf = ([a, b, c]) => {
  const [p, q] = [b, c].map((point) => point.map((v, k) => v - a[k]));
  const normal = [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]];
  const long = Math.hypot(...normal) * Math.sign(normal[2]);
  return normal.map((v) => v / long);
};

function buildWall(sketch, wall, openings, height, { outward, borders = [], pitch, roofed = false, scale = height, cuts = [], corners = [] } = {}) {
  const { long, u, half, at, reach } = trace(wall);
  if (!long) return;
  const tall = wall.height ?? height;
  const holes = holesIn(wall, openings, scale);
  const colour = rgb(WALL);
  const masonry = wall.indoors ? colour : brickOf(wall);
  const outside = wall.indoors || outward;
  const section = sectionOf(wall, { u, half, long }, outside, wall.indoors ? BRICK : masonry);
  const finishes = finishesOf(wall);
  const roof = pitch && crown(pitch);
  const crest = (p) => (roof ? roof.at(p[1]) + (roofed ? ROOF_GRIP : 0) : tall);
  const finished = (index, from, to, z0, z1) => {
    const own = finishes.filter(({ side }) => side === index);
    const between = (values, low, high) => [low, ...values.filter((v) => v > low && v < high).sort((p, q) => p - q), high];
    const out = index ? -half : half;
    const normal = [-u[1] * Math.sign(out), u[0] * Math.sign(out), 0];
    const columns = between(own.flatMap(({ ends }) => ends), from, to);
    const rows = between(own.map(({ top }) => top), z0, z1);
    for (const [i, a] of columns.slice(0, -1).entries()) {
      for (const [k, low] of rows.slice(0, -1).entries()) {
        const [b, high] = [columns[i + 1], rows[k + 1]];
        const match = own.find(({ ends, top }) => a >= ends[0] && b <= ends[1] && high <= top);
        sketch.face([[...at(a, out), low], [...at(b, out), low], ...[b, a].map((d) => at(d, out)).map((p) => [...p, high === tall ? crest(p) : high])], normal, match?.colour ?? colour);
      }
    }
  };
  const topped = (ring) => ring.map((p) => [...p, crest(p)]);
  const away = outward && Math.sign(outward[0] * -u[1] + outward[1] * u[0]);
  const frameAt = (d) => {
    const { opening } = holes.find(({ from, to }) => d > from - 1 && d < to + 1) ?? {};
    const lean = Math.cos((opening?.angle ?? 0) * RAD) * u[0] + Math.sin((opening?.angle ?? 0) * RAD) * u[1];
    return Math.max(-half, Math.min(half, (opening?.offset ?? 0) * Math.sign(lean)));
  };
  const halves = (d) => [[away * half, frameAt(d), masonry], [frameAt(d), -away * half, colour]];
  const jamb = (d, side, z0, z1) => {
    for (const [a, b, tone] of halves(d)) {
      const [p, q] = [at(d, a), at(d, b)];
      sketch.face([[...p, z0], [...q, z0], ...[q, p].map((point) => [...point, z1 === tall ? crest(point) : z1])], [side * u[0], side * u[1], 0], tone);
    }
  };
  const box = (from, to, z0, z1, open) => {
    const stops = [from, ...cuts.filter((cut) => cut > from + 0.01 && cut < to - 0.01), to];
    stops.slice(1).forEach((stop, i, { length }) => block(stops[i], stop, z0, z1, [open, i > 0 && 3, i < length - 1 && 1]));
  };
  const layer = (from, to, z0, z1, rest = [-Infinity, Infinity]) => {
    const [origin, high] = [u[0] ? wall.x1 : wall.y1, z1 === tall];
    const first = sketch.order;
    const place = ([d, across]) => {
      const p = at(d, (across - half) * (u[0] - u[1]));
      return [...p, high ? crest(p) : z1];
    };
    const outermost = outside?.[u[0] ? 1 : 0] > 0 ? 2 : 0;
    const inside = ({ side, limits }, index) => ([d]) => side * (limits[Math.abs(outermost - index)] - d);
    const inset = !high && wall.niche ? HOLE_OVERLAP : 0;
    const strips = section.map(({ tone, start, end, ...strip }) => {
      const [a, b] = [Math.max(from, start - origin), Math.min(to, end - origin)];
      const [near, away] = [Math.max(rest[0], strip.from, inset), Math.min(rest[1], strip.to, 2 * half - inset)];
      return { tone, ring: a < b && near < away ? [[a, near], [b, near], [b, away], [a, away]] : [] };
    });
    const draw = (rings) => {
      for (const { tone, ring } of rings) {
        sketch.order++;
        if (ring.length < 3) continue;
        const points = ring.map(place);
        sketch.face(points, normalOf(points), tone);
      }
    };
    sketch.foot = z0;
    if (wall.frame) sketch.order -= CORNER_LAYER;
    draw(strips);
    sketch.order = first + CORNER_LAYER;
    if (corners.length) draw(strips.map(({ tone, ring }, index) => ({ tone, ring: corners.reduce((rest, corner) => clip(rest, inside(corner, index)), ring) })));
    if (!high && !wall.niche) {
      sketch.order++;
      sketch.foot = z1 - SILL_COVER;
      for (const [a, b, tone] of outward ? halves((from + to) / 2) : [[half, -half, colour]]) sketch.face([at(from, a), at(to, a), at(to, b), at(from, b)].map((p) => [...p, z1]), [0, 0, 1], tone);
    }
    sketch.order = first;
    sketch.foot = undefined;
  };
  const block = (from, to, z0, z1, open) => {
    if (to - from < 0.01 || z1 - z0 < 0.01) return;
    const base = slab(at(from), at(to), half);
    const front = outward && (outward[0] * -u[1] + outward[1] * u[0] > 0 ? 0 : 2);
    const outside = [front, from < 0 ? 3 : front, to > long ? 1 : front];
    const jambs = outward ? [[3, from, -1], [1, to, 1]].filter(([i]) => !open.includes(i) && !outside.includes(i)) : [];
    const brick = (i) => outward && outside.includes(i);
    const special = [0, 2].filter((i) => !brick(i) && finishes.some(({ side }) => side === i));
    const sides = [0, 1, 2, 3].map((i) => (open.includes(i) || special.includes(i) || jambs.some(([side]) => side === i) ? null : brick(i) ? (bordering(borders, base[i], base[(i + 1) % 4]) ? CUT : masonry) : (i % 2 && finishes.find(({ side }) => side === i)?.colour) || colour));
    sketch.solid(base.map((p) => [...p, z0]), z1 === tall ? topped(base) : base.map((p) => [...p, z1]), colour, { lines: !!roof, sides, open: true });
    for (const [, d, side] of jambs) jamb(d, side, z0, z1);
    layer(from, to, z0, z1);
    for (const index of special) finished(index, from, to, z0, z1);
  };
  const recess = ({ from, to, z0, z1, side, hole }) => {
    const across = (out) => out * (u[0] - u[1]) + half;
    const [outer, inner] = [-side * half, side * (half - hole)];
    const stops = [from, ...cuts.filter((cut) => cut > from && cut < to), to];
    for (const [i, stop] of stops.slice(1).entries()) {
      const base = [[stops[i], outer], [stop, outer], [stop, inner], [stops[i], inner]].map(([d, out]) => at(d, out));
      sketch.solid(base.map((p) => [...p, z0 - HOLE_OVERLAP]), base.map((p) => [...p, z1 + HOLE_OVERLAP]), colour, { lines: false, open: true });
      layer(stops[i], stop, z0, z1, [across(outer), across(inner)].sort((p, q) => p - q));
    }
  };
  const rise = (from, to, z0) => {
    const ridge = roof && u[1] ? (roof.middle - wall.y1) / u[1] : from;
    if (ridge > from && ridge < to) [[from, ridge, 1], [ridge, to, 3]].forEach(([a, b, open]) => box(a, b, z0, tall, open));
    else box(from, to, z0, tall);
  };
  outlineHoles(sketch, wall, holes);
  const cheeks = ({ opening, from, to, z0, z1 }) => {
    const out = outward[0] * -u[1] + outward[1] * u[0] > 0 ? 1 : -1;
    const middle = (from + to) / 2;
    for (const [a, b] of [[from, middle - opening.slit / 2], [middle + opening.slit / 2, to]]) {
      sketch.prism([at(a, out * SLIT_DEPTH), at(b, out * SLIT_DEPTH), at(b, out * half), at(a, out * half)], z0, z1, masonry, 1, false);
    }
  };
  if (wall.cove) {
    buildLights(sketch, wall);
    sketch.solid(coveOf(wall).map((p) => [...p, wall.cove.low]), coveOf(wall).map((p) => [...p, tall]), colour, { sides: [null] });
  }
  const vault = ({ opening, from, to, z1 }) => {
    const { bricks, bearing, splay, joint, mortar, relief, tint } = ARCH;
    const span = to - from + 2 * bearing;
    const low = (share) => from - bearing + span * share;
    const high = (share) => low(share) + splay * (2 * share - 1);
    for (const side of [-1, 1]) {
      const stone = (start, end, out, tone) => sketch.face([[low(start), z1], [low(end), z1], [high(end), z1 + ARCH.tall], [high(start), z1 + ARCH.tall]].map(([d, z]) => [...at(d, side * (half + out)), z]), [-u[1] * side, u[0] * side, 0], tone);
      stone(0, 1, mortar, rgb(opening.arch.mortar));
      for (let i = 0; i < bricks; i++) {
        const shade = 1 + tint * (((i * 5) % 7) / 6 - 0.5);
        stone((i + joint) / bricks, (i + 1 - joint) / bricks, relief, rgb(opening.arch.color).map((v) => v * shade));
      }
    }
  };
  const tuck = (d) => (outward && !bordering(borders, at(d, -half), at(d, half)) ? CORNER_TUCK : 0);
  const niches = nicheOf(wall);
  const stops = [tuck(-half) - half, ...[...holes, ...niches].sort((p, q) => p.from - q.from).flatMap((hole) => [hole.from, hole.to]), long + half - tuck(long + half)];
  for (let i = 0; i < stops.length; i += 2) rise(stops[i], stops[i + 1], 0);
  for (const niche of niches) {
    box(niche.from, niche.to, 0, niche.z0);
    rise(niche.from, niche.to, niche.z1);
    recess(niche);
  }
  buildNiche(sketch, wall, cuts);
  for (const hole of holes) {
    box(hole.from - HOLE_OVERLAP, hole.to + HOLE_OVERLAP, 0, hole.z0);
    rise(hole.from - HOLE_OVERLAP, hole.to + HOLE_OVERLAP, hole.z1);
    if (hole.opening.slit && outward) cheeks(hole);
    if (hole.opening.arch) vault(hole);
  }
}

function buildColumn(sketch, wall, ring, height, { outward, borders, pitch, roofed }) {
  const roof = pitch && crown(pitch);
  const brick = brickOf(wall);
  const top = ring.map((p) => [...p, roof ? roof.at(p[1]) + (roofed ? ROOF_GRIP : 0) : height]);
  const sides = ring.map((p, i) => (bordering(borders, p, ring[(i + 1) % 4]) ? CUT : brick));
  sketch.solid(ring.map((p) => [...p, 0]), top, brick, { sides, lines: !!roof, cover: pierTop(ring, brick, outward) });
}

const shells = new WeakMap();

function shellOf(walls, openings, height, options) {
  const key = JSON.stringify([height, options]);
  const known = shells.get(walls) ?? new Map();
  shells.set(walls, known);
  if (!known.has(key)) known.set(key, buildShell(walls, openings, height, options));
  return known.get(key);
}

function buildShell(walls, openings, height, { scale, alpha, pitch }) {
  const sketch = new Sketch();
  const roof = pitch && crown(pitch);
  const round = (v) => Math.round(v * 100) / 100;
  const around = (points) => [0, 1].map((k) => [Math.min, Math.max].map((most) => round(most(...points.map((p) => p[k])))));
  const upright = walls.filter((wall) => trace(wall).long);
  const blocks = upright.flatMap((wall) => {
    const { long, half, at } = trace(wall);
    const tall = wall.height ?? height;
    const holes = holesIn(wall, openings, scale).map(({ from, to, z0, z1 }) => [...around([at(from, -half), at(to, half)]), [z0, z1].map(round)]);
    if (wall.cove) {
      buildLights(sketch, wall);
      sketch.solid(coveOf(wall).map((p) => [...p, wall.cove.low]), coveOf(wall).map((p) => [...p, tall]), rgb(WALL), { alpha: 0 });
    }
    if (roof) {
      const own = Object.assign(new Sketch(), { stride: SLICE_STEP });
      buildWall(own, wall, openings, height, { pitch, scale });
      sketch.edges.append(own.edges);
    }
    return [
      { box: [...around([at(-half, -half), at(long + half, half)]), [0, tall]], holes },
      ...columnsOf(wall).map(({ ring }) => ({ box: [...around(ring), [0, tall]], holes: [] })),
      ...(wall.cove ? [{ box: [...around(coveOf(wall)), [wall.cove.low, tall]], holes: [] }] : []),
    ];
  });
  const finishes = upright.flatMap(finishesOf).map(({ face, outward, top, colour }) => {
    const [xs, ys] = around(face);
    const axis = xs[0] === xs[1] ? 0 : 1;
    return { axis, outward, at: [xs, ys][axis][0], along: [xs, ys][1 - axis], top, colour };
  });
  const lines = [0, 1, 2].map((k) => blocks.flatMap(({ box, holes }) => [box, ...holes].flatMap((extent) => extent[k])));
  for (const { axis, along, top } of finishes) {
    lines[1 - axis].push(...along);
    if (top < height) lines[2].push(top);
  }
  if (roof) lines[1].push(...steps(pitch.to - pitch.from).map((step) => round(pitch.from + step)));
  if (roof) lines[1].push(roof.middle, ...lines[2].flatMap((z) => [-1, 1].map((side) => round(roof.middle + (side * (pitch.ridge - z)) / roof.slope))));
  const stops = lines.map((line) => [...new Set(line)].sort((p, q) => p - q));
  const size = stops.map(({ length }) => length - 1);
  const cells = new Uint8Array(size[0] * size[1] * size[2]);
  const index = ([i, j, k]) => (i * size[1] + j) * size[2] + k;
  const middle = (k, i) => (stops[k][i] + stops[k][i + 1]) / 2;
  const filled = (cell) => cell.every((v, k) => v >= 0 && v < size[k]) && cells[index(cell)];
  for (const { box, holes } of blocks) {
    const [from, to] = [0, 1].map((end) => box.map((extent, k) => stops[k].indexOf(extent[end])));
    for (let i = from[0]; i < to[0]; i++) for (let j = from[1]; j < to[1]; j++) for (let k = from[2]; k < to[2]; k++) {
      const spot = [i, j, k].map((v, axis) => middle(axis, v));
      if (roof && roof.at(spot[1]) <= stops[2][k]) continue;
      if (!holes.some((hole) => hole.every(([low, high], axis) => spot[axis] > low && spot[axis] < high))) cells[index([i, j, k])] = 1;
    }
  }
  const plain = rgb(WALL);
  const capped = new Map();
  const capOf = (cell) => {
    let [i, j, k] = cell;
    while (filled([i, j, k - 1])) k--;
    const foot = stops[2][k];
    if (!capped.has(foot)) capped.set(foot, Object.assign([...plain], { foot }));
    return capped.get(foot);
  };
  sketch.order++;
  for (const [axis, side] of [[0, -1], [0, 1], [1, -1], [1, 1], [2, 1]]) {
    const [u, v] = axis === 2 ? [0, 1] : [1 - axis, 2];
    const normal = [0, 1, 2].map((k) => (k === axis ? side : 0));
    for (let i = 0; i < size[axis]; i++) {
      const plane = stops[axis][side > 0 ? i + 1 : i];
      const cap = axis === 2 && plane === height && !roof;
      const own = finishes.filter((finish) => finish.axis === axis && finish.at === plane && finish.outward[axis] * side > 0);
      const tones = Array.from({ length: size[u] }, (_, a) => Array.from({ length: size[v] }, (__, b) => {
        const cell = Object.assign([], { [axis]: i, [u]: a, [v]: b });
        if (!filled(cell) || filled(cell.map((at, k) => at + normal[k]))) return undefined;
        if (axis === 2) return capOf(cell);
        const [along, up] = [middle(u, a), middle(v, b)];
        return own.find((finish) => along > finish.along[0] && along < finish.along[1] && up < finish.top)?.colour ?? plain;
      }));
      tones.forEach((column, a) => column.forEach((tone, b) => {
        if (!tone || !tones[a][b]) return;
        let [c, d] = [a + 1, b + 1];
        while (!(roof && v === 1) && tones[a][d] === tone) d++;
        while (!(roof && u === 1) && tones[c]?.slice(b, d).every((other) => other === tone)) c++;
        for (let x = a; x < c; x++) tones[x].fill(undefined, b, d);
        const corners = [[a, b], [c, b], [c, d], [a, d]].map(([p, q]) => {
          const point = Object.assign([], { [axis]: plane, [u]: stops[u][p], [v]: stops[v][q] });
          return roof ? [point[0], point[1], Math.min(point[2], roof.at(point[1]))] : point;
        });
        const rise = corners[2][2] - corners[1][2];
        const tilted = axis === 2 && rise ? [0, -rise / (corners[2][1] - corners[1][1]), 1] : normal;
        sketch.foot = tone.foot;
        sketch.face(corners, tilted, tone, tone === plain || axis === 2 ? alpha : Math.max(alpha, FINISH_OPACITY));
        sketch.foot = undefined;
        if (cap) Object.assign(sketch.clear.centres.at(-1), { cap });
      }));
    }
  }
  return sketch;
}

function outlineWalls(sketch, walls, height) {
  const blocks = walls.flatMap((wall) => {
    const long = Math.hypot(wall.x2 - wall.x1, wall.y2 - wall.y1);
    if (!long) return [];
    const u = [(wall.x2 - wall.x1) / long, (wall.y2 - wall.y1) / long];
    const half = (wall.thickness ?? 8) / 2;
    const ring = [[-half, -half], [long + half, -half], [long + half, half], [-half, half]]
      .map(([x, y]) => [wall.x1 + u[0] * x - u[1] * y, wall.y1 + u[1] * x + u[0] * y]);
    return [{ ring, tall: wall.height ?? height }];
  });
  const sides = ({ ring }) => ring.map((p, i) => {
    const q = ring[(i + 1) % 4];
    const long = Math.hypot(q[0] - p[0], q[1] - p[1]);
    return { p, q, long, d: [(q[0] - p[0]) / long, (q[1] - p[1]) / long], n: [(q[1] - p[1]) / long, (p[0] - q[0]) / long] };
  });
  const above = ({ p, n }, [x, y]) => (x - p[0]) * n[0] + (y - p[1]) * n[1];
  const corners = new Map();
  blocks.forEach((block, index) => {
    const others = blocks.map((other, i) => ({ i, tall: other.tall, sides: sides(other) })).filter(({ i, tall }) => i !== index && tall >= block.tall);
    for (const side of sides(block)) {
      const cuts = [0, side.long];
      for (const edge of others.flatMap((o) => o.sides)) {
        const [from, to] = [above(edge, side.p), above(edge, side.q)];
        if (Math.abs(from - to) > 1e-6) cuts.push((side.long * from) / (from - to));
      }
      const stops = cuts.filter((t) => t >= 0 && t <= side.long).sort((a, b) => a - b);
      const at = (t) => side.p.map((v, k) => v + side.d[k] * t);
      stops.slice(1).forEach((to, i) => {
        if (to - stops[i] < 0.05) return;
        const centre = at((to + stops[i]) / 2);
        const hidden = others.some((other) => {
          const reach = other.sides.map((edge) => above(edge, centre));
          if (reach.some((v) => v > 0.05)) return false;
          const shared = other.sides.find((_, k) => reach[k] > -0.05);
          return !shared || shared.n[0] * side.n[0] + shared.n[1] * side.n[1] < 0 || other.i < index;
        });
        if (hidden) return;
        const [a, b] = [at(stops[i]), at(to)];
        const normal = [...side.n, 0];
        sketch.edge([...a, block.tall], [...b, block.tall], [0, 0, 1], normal, 0);
        sketch.edge([...a, 0], [...b, 0], [0, 0, -1], normal);
        for (const point of [a, b]) {
          const key = `${point.map((v) => Math.round(v * 5))}:${block.tall}`;
          corners.set(key, { point, tall: block.tall, normals: [...(corners.get(key)?.normals ?? []), normal] });
        }
      });
    }
  });
  for (const { point, tall, normals } of corners.values()) {
    const other = normals.find((n) => Math.abs(n[0] * normals[0][1] - n[1] * normals[0][0]) > 0.05);
    if (other) sketch.edge([...point, 0], [...point, tall], normals[0], other);
  }
}

function outwardOf(walls) {
  const crosses = ([x, y], [dx, dy]) => walls.some((wall) => {
    const [ex, ey] = [wall.x2 - wall.x1, wall.y2 - wall.y1];
    const spread = dx * ey - dy * ex;
    const [px, py] = [wall.x1 - x, wall.y1 - y];
    const along = (px * dy - py * dx) / spread;
    return Math.abs(spread) > 1e-6 && along >= 0 && along <= 1 && (px * ey - py * ex) / spread > 0;
  });
  const indoors = (point) => [[1, 0], [-1, 0], [0, 1], [0, -1]].every((direction) => crosses(point, direction));
  return (wall) => {
    const { long, u, half, at } = trace(wall);
    const beside = (side) => [0.1, 0.3, 0.5, 0.7, 0.9].some((part) => indoors(at(long * part, side * (half + 10))));
    const [ahead, behind] = [beside(1), beside(-1)];
    return ahead === behind ? undefined : [-u[1], u[0]].map((v) => (ahead ? -v : v));
  };
}

function solidWalls(floor, { storey, base, height, inner, states, doors }) {
  const openings = floor.openings ?? [];
  const walls = (floor.walls ?? []).filter((wall) => trace(wall).long);
  const outwards = new Map(walls.map((wall) => [wall, outwardOf(walls)(wall)]));
  const borders = walls.filter((wall) => wall.shared && outwards.get(wall)).map((wall) => {
    const normal = outwards.get(wall);
    return { normal, reach: normal[0] * wall.x1 + normal[1] * wall.y1 + trace(wall).half };
  });
  const rampsOf = (wall) => {
    const { long, half, at } = trace(wall);
    return [[0, 1], [long, -1]].flatMap(([end, step]) => {
      const [x, y] = at(end);
      const outer = walls.find((other) => {
        if (!outwards.get(other)) return false;
        const { long: length, u, half: depth } = trace(other);
        const along = (x - other.x1) * u[0] + (y - other.y1) * u[1];
        const off = Math.abs((x - other.x1) * u[1] - (y - other.y1) * u[0]);
        return along > -depth && along < length + depth && off <= depth + half + ROOF_GRIP && Math.abs(u[0] * (at(1)[0] - at(0)[0]) + u[1] * (at(1)[1] - at(0)[1])) < 0.26;
      });
      if (!outer) return [];
      const leader = walls.find(({ id }) => id === wall.slopeWith?.[outer.id]);
      const [nx, ny] = outwards.get(outer);
      const depth = trace(outer).half;
      const face = nx * outer.x1 + ny * outer.y1 - depth;
      return [{ outer: leader ?? outer, plane: [-nx, -ny, face], cuts: Array.from({ length: RAMP_STEPS + 1 }, (_, i) => end + step * ((RAMP * i) / RAMP_STEPS - (face - nx * x - ny * y))) }];
    });
  };
  const meets = (a, b) => {
    const { long, u, half } = trace(a);
    return [[b.x1, b.y1], [b.x2, b.y2]].some(([x, y]) => {
      const along = (x - a.x1) * u[0] + (y - a.y1) * u[1];
      const off = Math.abs((x - a.x1) * u[1] - (y - a.y1) * u[0]);
      return along > -half - ROOF_GRIP && along < long + half + ROOF_GRIP && off <= half + trace(b).half + ROOF_GRIP;
    });
  };
  const sloping = new Map(walls.map((wall) => [wall, outwards.get(wall) ? [] : rampsOf(wall)]));
  const between = (wall) => {
    const planes = new Map([...sloping].filter(([other]) => other !== wall && (meets(other, wall) || meets(wall, other))).flatMap(([, ramps]) => ramps.map(({ outer, plane }) => [outer, plane])));
    return [...planes].flatMap(([outer, plane]) => {
      const reach = [[wall.x1, wall.y1], [wall.x2, wall.y2]].map(([x, y]) => plane[0] * x + plane[1] * y + plane[2]);
      const sides = [...sloping].filter(([other, ramps]) => other !== wall && ramps.some((ramp) => ramp.outer === outer) && (meets(other, wall) || meets(wall, other)));
      return sides.length > 1 && Math.abs(reach[0] - reach[1]) < 1 && reach[0] < RAMP ? [{ outer, plane, cuts: [] }] : [];
    });
  };
  const besideOf = (wall, { x1, y1, x2, y2 }) => walls.filter((other) => {
    if (other === wall || !outwards.get(other)) return false;
    const { long, u, half } = trace(other);
    const [dx, dy] = [(x1 + x2) / 2 - other.x1, (y1 + y2) / 2 - other.y1];
    const along = dx * u[0] + dy * u[1];
    const corner = trace(wall).half + COLUMN;
    return Math.abs(outwards.get(other)[0] * outwards.get(wall)[0] + outwards.get(other)[1] * outwards.get(wall)[1]) < 0.5 && along > -corner && along < long + corner && Math.abs(dx * u[1] - dy * u[0]) <= half + COLUMN;
  }).map((other) => outwards.get(other));
  const cornersOf = (wall) => {
    if (wall.indoors || !outwards.get(wall)) return [];
    const { long, u, half, at } = trace(wall);
    return [[0, -1], [long, 1]].flatMap(([end, side]) => {
      const [x, y] = at(end);
      const other = walls.find((one) => {
        if (one === wall || one.indoors || !outwards.get(one)) return false;
        const { long: length, u: along, half: depth } = trace(one);
        const [dx, dy] = [x - one.x1, y - one.y1];
        const reach = dx * along[0] + dy * along[1];
        return Math.abs(along[0] * u[0] + along[1] * u[1]) < 0.26 && reach > -depth && reach < length + depth && Math.abs(dx * along[1] - dy * along[0]) <= depth + half;
      });
      if (!other) return [];
      const [nx, ny] = outwards.get(other);
      const { half: depth } = trace(other);
      const facing = nx * u[0] + ny * u[1];
      const face = nx * (other.x1 - wall.x1) + ny * (other.y1 - wall.y1) + depth;
      const wins = !wall.shared === !other.shared ? Math.abs(u[0]) > 0.5 : !wall.shared;
      return [cornerOf({ side, wins, thick: 2 * depth, reach: (deep) => (face - deep) / facing })];
    });
  };
  const built = walls.flatMap((wall) => {
    const outward = outwards.get(wall);
    const ramps = outward ? [] : wall.lowersWith ? wall.lowersWith.map((id) => ({ outer: walls.find((other) => other.id === id), plane: [0, 0, 0], cuts: [] })) : [...sloping.get(wall), ...between(wall)];
    const reach = wall.height ?? (outward ? height : inner);
    const tall = floor.pitch ? Math.max(...[wall.y1, wall.y2, Math.min(Math.max(wall.y1, wall.y2), Math.max(Math.min(wall.y1, wall.y2), crown(floor.pitch).middle))].map(crown(floor.pitch).at)) : reach;
    const holes = holesIn(wall, openings, floor.wallHeight);
    const owned = holes.map(({ opening }) => opening);
    const corners = cornersOf(wall);
    const facing = wall.indoors || outward;
    const solids = facing && !wall.frame ? solidsOf(wall, trace(wall), { base, tall, holes, corners, outward: facing, masonry: wall.indoors ? BRICK : brickOf(wall) }) : [];
    const sketch = new Sketch();
    sketch.base = base;
    const slopes = ramps.flatMap(({ cuts }) => cuts).sort((p, q) => p - q);
    buildWall(sketch, wall, openings, reach, { outward, borders, pitch: floor.pitch, roofed: true, corners, scale: floor.wallHeight, cuts: floor.pitch ? [...steps(trace(wall).long), ...slopes].sort((p, q) => p - q) : slopes });
    const finer = slopes.flatMap((cut) => Array.from({ length: DOOR_STEPS }, (_, i) => cut + (i * RAMP) / RAMP_STEPS / DOOR_STEPS));
    const { reach: along } = trace(wall);
    for (const opening of owned) buildOpening(sketch, opening, floor.wallHeight, states, { limb: limbOf(doors, opening.id), solid: true, cuts: finer.map((cut) => cut - along(opening[wall.x1 === wall.x2 ? "y" : "x"])).sort((p, q) => p - q) });
    buildShelves(sketch, wall);
    const columns = columnsOf(wall).map((column) => {
      const own = Object.assign(new Sketch(), { base });
      buildColumn(own, wall, column.ring, reach, { outward, borders, pitch: floor.pitch, roofed: true });
      return { place: column, sketch: own, owned: [], outward, beside: besideOf(wall, column), ramps: [] };
    });
    return [{ wall, place: wall, sketch, owned, outward, ramps, solids, reveal: wall.reveal }, ...columns].map((part) => ({ ...part, storey, base, tall, room: floor.pitch ? tall : Math.min(reach, floor.wallHeight) }));
  });
  const sketches = new Map(built.map(({ wall, sketch }) => [wall, sketch]));
  return built.map((wall) => ({ ...wall, ramps: wall.ramps.map(({ outer, plane }) => ({ outer: sketches.get(outer), plane })) }));
}

const drawn = new WeakMap();
const UPRIGHT = DETAILS - 1;
const GRAINED = new Set(["wood", "birch", "ribbed"]);

function grainOf(bottom, top, grain, angle = 0) {
  if (grain !== undefined) return Math.round((((((grain + angle) % 180) + 180) % 180) / 180) * UPRIGHT) % UPRIGHT;
  const edges = [[bottom[0], top[0]], ...bottom.map((p, i) => [p, bottom[(i + 1) % bottom.length]])].map(([p, q]) => q.map((v, k) => v - p[k]));
  const [x, y, z] = edges.reduce((a, b) => (Math.hypot(...b) > Math.hypot(...a) ? b : a));
  return Math.abs(z) > Math.hypot(x, y) ? UPRIGHT : Math.round((((Math.atan2(y, x) + Math.PI) % Math.PI) / Math.PI) * UPRIGHT) % UPRIGHT;
}

const limbOf = (doors, id) => doors.findIndex((door) => door.id === id) + 1;

function pieceOf(piece, states, { symbols, lamps, doors, flues }) {
  const model = symbols[piece.type];
  if (!model || piece.flat) return undefined;
  const on = running(states[piece.entity]);
  const known = drawn.get(piece);
  if (known?.on === on) return known.own;
  const own = new Sketch();
  drawn.set(piece, { on, own });
  const colour = rgb((on && piece.activeColor) || piece.color || "#9e9e9e");
  const c = Math.cos((piece.angle ?? 0) * RAD);
  const s = Math.sin((piece.angle ?? 0) * RAD);
  const lift = piece.elevation?.from ?? 0;
  const tall = (piece.height3d ?? model.size.height) / model.size.height;
  const place = ([x, y, z]) => {
    const dx = (x / model.size.width - 0.5) * piece.w;
    const dy = (y / model.size.depth - 0.5) * piece.h;
    return [piece.x + dx * c - dy * s, piece.y + dx * s + dy * c, lift + z * tall];
  };
  const [leanX = 0, leanY = 0] = piece.lean ?? [];
  const scale = Math.min(1, Math.max(piece.w / model.size.width, piece.h / model.size.depth));
  const lamp = lamps.findIndex(({ id }) => id === piece.lamp);
  const shine = (base) => textured(base, "glow", lamp);
  const lining = piece.lining && rgb(piece.lining);
  const whole = lamp >= 0 && !lining && !model.parts.some(({ glow }) => glow);
  const door = limbOf(doors, piece.door);
  const grip = door && !(piece.swing?.handle) ? door + 0.5 : door;
  const buried = piece.flue === "inside";
  const build = () => {
    for (const part of partsOf(model, scale, piece.taper)) {
      const texture = part.texture ?? (part.color || on ? undefined : piece.texture);
      const base = part.color ? rgb(part.color) : colour;
      const signals = on && piece.activeColor && !part.color;
      if (part.quads) {
        const [from, to] = [[0, 0, 0], [...part.drift, 1]].map(place);
        own.mesh(part.points.map(place), part.quads, textured(base, texture), part.buried, part.drift.some(Boolean) ? [0, 1].map((k) => (to[k] - from[k]) / (to[2] - from[2])) : undefined);
        continue;
      }
      const bottom = part.bottom.map(place);
      const top = part.top.map(place).map(([x, y, z]) => [x + leanX, y + leanY, z]);
      const dressed = lamp >= 0 && (whole || part.glow) ? shine(base) : textured(base, signals ? "bright" : texture, GRAINED.has(texture) ? grainOf(bottom, top, part.grain, piece.angle) : part.row);
      own.limb = piece.hanging ? HANGING : piece.shadow === false ? SHADOWLESS : part.moves || !model.parts.some(({ moves }) => moves) ? grip : 0;
      own.solid(bottom, top, dressed, { foot: piece.hanging ? 0 : undefined, alpha: part.alpha, lines: !part.hidden && !part.plain && !buried, sides: part.sides ?? (part.plain || buried ? part.bottom.map(() => null) : undefined), open: part.open || piece.flue, concave: part.concave, back: part.back, lining: part.lining ? dressed : lamp >= 0 && lining ? shine(lining) : lining });
      if (piece.flue) {
        const { order } = own;
        own.foot = lift;
        own.order += STACK_LAYER;
        for (const { tone, ring } of stackTop(piece, dressed, flues.findIndex((flue) => flue.piece === piece) + 1)) own.face(ring.map((p) => [...p, top[0][2]]), [0, 0, 1], tone);
        Object.assign(own, { order, foot: undefined });
      }
      if (part.mirror) own.mirror(top, [-s, c, 0]);
    }
  };
  own.toned(on && piece.activeColor ? [...colour, 1] : undefined, () => own.pick("furniture", piece, build));
  return own;
}

const offsetFrom = (place, { x, y }) => {
  const { long, u, at } = trace(place);
  const spot = at(Math.max(0, Math.min(long, (x - place.x1) * u[0] + (y - place.y1) * u[1])));
  return [x - spot[0], y - spot[1]];
};
const nearest = (walls, distance) => walls.reduce((best, wall) => (distance(wall) < distance(best) ? wall : best));

const holderOf = (walls, piece) => nearest(walls, ({ outward, place }) => {
  if (!outward) return Infinity;
  const [dx, dy] = offsetFrom(place, piece);
  return dx * outward[0] + dy * outward[1] > 0 ? Math.hypot(dx, dy) - trace(place).half : Infinity;
});

const breastOf = (walls, piece) => nearest(walls.filter(({ ramps }) => ramps.length), ({ place }) => Math.hypot(...offsetFrom(place, piece)));

function furnish(sketch, floor, states, kit, veilFor) {
  for (const area of floor.areas ?? []) {
    sketch.floor(area.points.map((p) => [p.x, p.y]), textured(rgb(area.color ?? "#777"), area.texture, Math.round(area.seam ?? 0) % TILE_SIZE));
  }
  for (const piece of floor.furniture ?? []) {
    const own = piece.outside !== true && piece.flue !== "inside" && pieceOf(piece, states, kit);
    if (own) (piece.reveal ? veilFor(piece.reveal, false, piece.door) : sketch).append(own);
  }
}

const lampsOf = (config) => storeysOf(config).flatMap(({ lamps = [], base, storey: high }, storey) => lamps.map(({ at: [x, y, z], outside, low = -2, ...lamp }) => ({
  ...lamp, storey, outside, at: [x, y, base + z], tone: rgb(lamp.color).map((v) => v * lamp.power), low: outside ? 0 : base + low, high: outside ? 1e6 : base + high,
})));

const kitOf = (config) => ({ lamps: lampsOf(config), symbols: symbolsOf(config), doors: doorsOf(config), flues: config.floors.flatMap(({ furniture = [], base = 0 }) => furniture.filter(({ flue }) => flue).map((piece) => ({ piece, base }))) });

const symbolsOf = (config) => ({ ...Object.fromEntries(Object.entries(config.symbols ?? {}).map(([k, v]) => [k, v.model3d]).filter(([, v]) => v)), ...MODELS });

const enclosure = (config, { walls, openings = [], storey, pitch }) => shellOf(walls, openings, storey, { scale: config.wallHeight, alpha: config.wallOpacity ?? 1, pitch });

const PREPARE_DELAY = 600;
const PREPARE_PAUSE = 25;
const PREPARE_MS = 6;

export function prepare(config, states, done) {
  const kit = kitOf(config);
  const waiting = [
    ...config.floors.flatMap((floor) => floor.furniture ?? []).map((piece) => () => pieceOf(piece, states, kit)),
    ...storeysOf(config).map((storey) => () => enclosure(config, storey)),
  ];
  const next = () => {
    const end = performance.now() + PREPARE_MS;
    while (waiting.length && performance.now() < end) waiting.shift()();
    timer = setTimeout(waiting.length ? next : done, PREPARE_PAUSE);
  };
  let timer = setTimeout(next, PREPARE_DELAY);
  return () => clearTimeout(timer);
}

function buildRoof(sketch, { pitch, sides: [left, right], overhang, thickness, courses, panels }, alpha) {
  const { middle, slope, at } = crown(pitch);
  const run = middle - pitch.from + overhang;
  const slice = (x0, x1, side, near, far, low, high) => {
    const ring = [[near, low], [far, low], [far, high], [near, high]].map(([out, [a, b]]) => [middle + side * out, at(middle + out) + (out === near ? a : b)]);
    return [x0, x1].map((x) => ring.map(([y, z]) => [x, y, z]));
  };
  for (const side of [-1, 1]) {
    const flat = Math.hypot(1, slope);
    const [out, lower] = [[0, (side * slope) / flat, 1 / flat], [0, side / flat, -slope / flat]];
    const under = out.map((v) => -v);
    for (let i = 0; i < courses; i++) {
      for (let part = 0; part < COURSE_SLICES; part++) {
        const [near, far] = [part, part + 1].map((step) => (run * (i + step / COURSE_SLICES)) / courses);
        const lip = [part, part + 1].map((step) => thickness + (LIP * step) / COURSE_SLICES);
        const last = part === COURSE_SLICES - 1;
        const [start, end] = slice(left, right, side, near, far, [0, 0], lip);
        sketch.solid(start, end, textured(rgb(i % 2 ? TILE.odd : TILE.even), "roof", i + (side > 0 ? DETAILS / 2 : 0)), { alpha, lines: false, back: true, cover: CUT, sides: [undefined, last ? undefined : null, undefined, part ? null : undefined] });
        for (const [ring, gable] of [[start, [-1, 0, 0]], [end, [1, 0, 0]]]) {
          sketch.edge(ring[3], ring[2], out, gable);
          sketch.edge(ring[0], ring[1], gable, under);
          if (last) sketch.edge(ring[2], i === courses - 1 ? ring[1] : ring[2].map((v, k) => v - (k === 2 ? LIP : 0)), lower, gable);
        }
        sketch.cutline(start[3], end[3], start[2][2]);
        sketch.cutline(start[0], end[0], start[1][2]);
        if (last) {
          sketch.cutline(start[2], end[2], start[2][2] - LIP);
          sketch.edge(start[2], end[2], out, lower);
        }
        if (last && i === courses - 1) sketch.edge(start[1], end[1], lower, under);
      }
    }
  }
  const { ridge } = pitch;
  const cap = [[middle - 11, ridge + thickness - 6], [middle + 11, ridge + thickness - 6], [middle + 6, ridge + thickness + 6], [middle - 6, ridge + thickness + 6]];
  sketch.solid(cap.map(([y, z]) => [left, y, z]), cap.map(([y, z]) => [right, y, z]), textured(rgb(TILE.ridge), "ridge"), { alpha, back: true, cover: CUT });
  if (!panels) return;
  const flat = 1 / Math.hypot(1, slope);
  for (let row = 0; row < panels.rows; row++) {
    for (let column = 0; column < panels.columns; column++) {
      const x = panels.x + column * (panels.width + panels.gap);
      const down = panels.top + row * (panels.height + panels.gap);
      const plate = (rim, low, high, colour) => {
        const [start, end] = slice(x + rim, x + panels.width - rim, 1, (down + rim) * flat, (down + panels.height - rim) * flat, [thickness + low, thickness + low], [thickness + high, thickness + high]);
        sketch.solid(start, end, rgb(colour), { lines: rim === 0, foot: at(middle + down * flat) + thickness + 11 });
      };
      plate(0, 7, 11, "#0f1114");
      plate(2.5, 11, 11.3, "#1c2430");
    }
  }
}

const around = (walls) => {
  const extent = (start, end, side) => walls.flatMap((w) => [w[start], w[end]].map((v) => v + (side * (w.thickness ?? 8)) / 2));
  return [Math.min(...extent("x1", "x2", -1)), Math.max(...extent("x1", "x2", 1)), Math.min(...extent("y1", "y2", -1)), Math.max(...extent("y1", "y2", 1))];
};

export const storeysOf = ({ floors }) => floors.filter(({ whole }) => !whole);
export const wholeOf = ({ floors }) => floors.find(({ whole }) => whole);

export function middleOf(config, floor) {
  const storeys = storeysOf(config);
  const [x0, x1, y0, y1] = around((floor.whole ? storeys.at(-2) : floor).walls);
  return [(x0 + x1) / 2, (y0 + y1) / 2];
}

export function buildHouse(config, states, { highest = Infinity, enclosed = true } = {}) {
  const kit = kitOf(config);
  const { wallHeight } = config;
  const whole = wholeOf(config);
  const storeys = storeysOf(config).map((storey) => ({ ...storey, wallHeight }));
  const sketch = new Sketch();
  const veils = new Map();
  const veilsOf = (storey, base) => (reveal, seeThrough = false, door) => {
    const key = JSON.stringify([storey, reveal, seeThrough, door]);
    if (!veils.has(key)) veils.set(key, { storey, reveal, seeThrough, door, sketch: Object.assign(new Sketch(), { base }) });
    return veils.get(key).sketch;
  };
  const claim = (storey, frame, build) => {
    const [faces, picks, mirrors] = [sketch.clear.centres, sketch.picks, sketch.mirrors].map((list) => [list, list.length]);
    build();
    for (const [list, from] of [faces, picks, mirrors]) for (const entry of list.slice(from)) Object.assign(entry, { storey, frame });
  };
  const starts = [...storeys, whole].map((floor, storey) => {
    const start = sketch.opaque.count;
    Object.assign(sketch, { base: floor.base ?? 0, order: 0 });
    if (storey <= highest) claim(storey, false, () => furnish(sketch, floor, states, kit, veilsOf(storey, sketch.base)));
    return start;
  });
  const frames = [];
  const enclose = (storey, frame) => {
    claim(storey, true, () => {
      sketch.clear.append(frame.clear, 0, 0);
      sketch.edges.append(frame.edges);
      sketch.picks.push(...frame.picks);
    });
    frames.push(frame);
  };
  const walls = storeys.flatMap((storey, index) => {
    if (index > highest) {
      frames.push(new Sketch());
      return [];
    }
    const { base, pitch, openings = [], walls: own } = storey;
    const reach = storey.storey + STOREY_OVERLAP;
    const veilFor = veilsOf(index, base);
    const frame = Object.assign(new Sketch(), { base });
    const details = (storey.furniture ?? []).filter(({ outside }) => outside === true).map((piece) => ({ piece, own: pieceOf(piece, states, kit) }));
    for (const { own: detail } of details) frame.append(detail);
    for (const opening of openings) buildOpening(opening.reveal ? veilFor(opening.reveal, true, opening.id) : frame, opening, wallHeight, states, { limb: limbOf(kit.doors, opening.id) });
    for (const wall of own) {
      buildShelves(frame, wall);
      buildNiche(frame, wall);
    }
    if (enclosed) frame.append(enclosure(config, config.floors.find(({ id }) => id === storey.id)));
    if (enclosed && !pitch) {
      outlineWalls(frame, [...own, ...own.flatMap(columnsOf)], reach);
      for (const wall of own) outlineHoles(frame, wall, holesIn(wall, openings, wallHeight));
    }
    const solid = solidWalls(storey, { storey: index, base, height: reach, inner: storey.storey - 1, states, doors: kit.doors });
    for (const { piece, own: detail } of details) {
      const holder = holderOf(solid, piece);
      holder.sketch.append(detail);
      holder.owned.push(piece);
    }
    for (const piece of (storey.furniture ?? []).filter(({ flue }) => flue === "inside")) breastOf(solid, piece).sketch.append(pieceOf(piece, states, kit));
    enclose(index, frame);
    return solid;
  });
  const [roof, glassRoof] = [1, SEE_THROUGH].map((alpha) => {
    const target = Object.assign(new Sketch(), { base: whole.roof.base });
    buildRoof(target, whole.roof, alpha);
    return target;
  });
  enclose(storeys.length, glassRoof);
  const box = around(storeys.flatMap((storey) => storey.walls));
  for (const { storey, sketch: { picks } } of veils.values()) sketch.picks.push(...picks.map((pick) => ({ ...pick, storey })));
  return {
    sketch, starts, frames, walls: [...walls, { sketch: roof, storey: storeys.length, base: whole.roof.base, tall: whole.height - whole.roof.base, owned: [], ramps: [] }], veils: [...veils.values()],
    solids: [...walls.flatMap(({ solids = [] }) => solids), ...kit.flues.flatMap(({ piece, base }, i) => stackSolids(piece, base, i + 1))],
    lamps: kit.lamps, doors: kit.doors, pits: storeys.flatMap(({ pits = [] }) => pits), box, tall: whole.height, radius: Math.hypot(box[1] - box[0], box[3] - box[2]) / 2 + 3,
  };
}
