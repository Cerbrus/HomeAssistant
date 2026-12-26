import MODELS from "../build/models.json";
import { DETAILS, Sketch, rgb, textured } from "./sketch.js";

const RAD = Math.PI / 180;
const WALL = "#dcdddb";
const CUT = textured(rgb("#b9bab8"), "cut");
const BRICK = textured(rgb("#96604c"), "brick");
const COLUMN = 7;
const TILE = { even: "#b8613f", odd: "#ae5a3a", ridge: "#9a4e33" };
const SEE_THROUGH = 0.35;
const FINISH_OPACITY = 0.65;
const WALL_SIDES = ["right", "end", "left", "start"];
const STOREY_OVERLAP = 0.3;
const CORNER_TUCK = 0.2;
const ROOF_GRIP = 6;
const SLIT_DEPTH = 4;
const GROOVE = 0.6;
const RAMP_STEPS = 10;
export const RAMP = 125;
const IDLE = new Set(["off", "unavailable", "unknown", "idle", "closed", "not_home"]);

export const activity = (entity) => entity?.attributes.hvac_action ?? entity?.state;

export const inside = (points, x, y) => points.reduce((odd, p, i) => {
  const q = points[(i + 1) % points.length];
  return p.y > y !== q.y > y && x < ((q.x - p.x) * (y - p.y)) / (q.y - p.y) + p.x ? !odd : odd;
}, false);

const circle = (r) => Array.from({ length: 28 }, (_, i) => [r + r * Math.cos((i * Math.PI) / 14), r + r * Math.sin((i * Math.PI) / 14)]);

const ROUNDING = [0, 0.35, 0.7, 1];
const FOLD_STEP = 7;
const SMOOTH_STEP = 26;

const wrinkles = (x, y) => 0.5 * Math.sin(x * 0.085 + 1.8 * Math.sin(y * 0.045)) + 0.35 * Math.sin(y * 0.11 + 2.1 * Math.sin(x * 0.05 + 1)) + 0.15 * Math.sin((x - y) * 0.21 + 0.6);

function cushion({ soft, round, bulge = 0, folds = 0, lean = [0, 0] }, at) {
  const half = soft.map((size) => size / 2);
  const curve = round.map((size, k) => Math.min(size, half[k]));
  const inner = half.map((size, k) => size - curve[k]);
  const stops = half.map((size, k) => {
    const corner = ROUNDING.map((part) => size - curve[k] * part);
    const parts = Math.max(1, Math.ceil((2 * inner[k]) / (folds ? FOLD_STEP : SMOOTH_STEP)));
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
  return { points, quads };
}

function modelParts(model, narrowing = 1) {
  const parts = [];
  const add = (part, offset) => {
    if (part.repeat) {
      for (let i = 0; i < part.repeat; i++) add(part.part, offset.map((v, k) => v + i * part.step[k]));
      return;
    }
    const { taper = narrowing, lean = [0, 0] } = part;
    const at = (part.position ?? [0, 0, 0]).map((v, k) => v + offset[k]);
    if (part.soft) {
      parts.push({ texture: part.texture, color: part.color, ...cushion(part, at) });
      return;
    }
    const upright = part.profile ?? (part.disc && circle(part.disc).map((p) => p.map((v) => v - part.disc)));
    const flat = upright ? upright.map(([x, z]) => [x + at[0], z + at[2]])
      : (part.box ? [[0, 0], [part.box[0], 0], [part.box[0], part.box[1]], [0, part.box[1]]]
        : part.cylinder ? circle(part.cylinder.radius) : part.extrude.polygon).map(([x, y]) => [x + at[0], y + at[1]]);
    const centre = [0, 1].map((k) => flat.reduce((sum, p) => sum + p[k], 0) / flat.length);
    const far = flat.map((p) => p.map((v, k) => centre[k] + (v - centre[k]) * taper + lean[k]));
    const [from, to] = upright ? part.y : [at[2], at[2] + (part.box?.[2] ?? part.cylinder?.height ?? part.extrude.height)];
    const place = (level) => ([u, v]) => (upright ? [u, level, v] : [u, v, level]);
    parts.push({ texture: part.texture, grain: part.grain, mirror: part.mirror, bottom: flat.map(place(from)), top: far.map(place(to)), alpha: part.hidden ? 0 : part.alpha ?? (part.material === "glass" ? 0.3 : 1), color: part.color, concave: part.concave, hidden: part.hidden, plain: part.plain, back: Boolean(upright) && !part.plain });
  };
  model.parts.forEach((part) => add(part, [0, 0, 0]));
  return parts;
}

const slab = (a, b, half) => {
  const long = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
  const n = [(-(b[1] - a[1]) / long) * half, ((b[0] - a[0]) / long) * half];
  return [[a[0] + n[0], a[1] + n[1]], [b[0] + n[0], b[1] + n[1]], [b[0] - n[0], b[1] - n[1]], [a[0] - n[0], a[1] - n[1]]];
};

function buildLeaf(sketch, { leaf, length }, at, z0, z1) {
  const { outside, inside, frame, out, glass, panels, handle } = leaf;
  const half = length / 2;
  const bar = (from, to, low, high, near, far, colour, shade = 1) => sketch.prism([at(from, out * near), at(to, out * near), at(to, out * far), at(from, out * far)], low, high, rgb(colour).map((v) => v * shade));
  bar(-half, 5 - half, z0, z1, -4, 4, frame);
  bar(half - 5, half, z0, z1, -4, 4, frame);
  bar(5 - half, half - 5, z1 - 5, z1, -4, 4, frame);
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
    sketch.over(() => {
      bar(grip - 1.5, grip + 1.5, 98, 116, ...(near < 0 ? [-4, -2.5] : [2.5, 4]), "#c3c8cd");
      bar(Math.min(grip, grip - handle * 12), Math.max(grip, grip - handle * 12), 108, 110, ...(near < 0 ? [-7, -5.5] : [5.5, 7]), "#c3c8cd");
    });
  }
  for (const [from, to] of panes) sketch.pane(at(from), at(to), low, high, rgb("#a9cdf0"), 0.35, glass.patterned ? sketch.rippled : sketch.clear);
}

function buildOpening(sketch, opening, height, states, solid = false) {
  if (opening.type === "passage") return;
  const c = Math.cos((opening.angle ?? 0) * RAD);
  const s = Math.sin((opening.angle ?? 0) * RAD);
  const { offset = 0, shutterOffset = 0 } = opening;
  const at = (d, shift = 0) => [opening.x + d * c - (offset + shift) * s, opening.y + d * s + (offset + shift) * c];
  const half = opening.length / 2;
  const { z0, z1 } = span(opening, height);
  sketch.pick("opening", opening, () => sketch.prism(slab(at(-half), at(half), 6), z0, z1, [0, 0, 0], 0, false));
  for (const { width, depth, shift, low, tall, color, texture } of opening.sills ?? []) {
    const [bottom, top] = [low, low + tall].map((z) => slab(at(-width / 2, shift), at(width / 2, shift), depth / 2).map((p) => [...p, z]));
    sketch.solid(bottom, top, textured(rgb(color), texture, GRAINED.has(texture) ? grainOf(bottom, top) : 0));
  }
  const cover = states[opening.shutterEntity];
  const position = cover ? cover.attributes.current_position ?? (cover.state === "closed" ? 0 : 100) : 0;
  const tone = position > 0 ? [...rgb(opening.shutterActiveColor ?? opening.activeColor ?? "#4fc3f7"), 1] : undefined;
  if (opening.leaf) buildLeaf(sketch, opening, at, z0, z1);
  else if (opening.panes) {
    const { rows = 1, columns = 1, stile = 12, bar = 9 } = opening.panes;
    const colour = rgb(opening.inactiveColor ?? "#cfd4da");
    const wide = (opening.length - 2 * stile - (columns - 1) * bar) / columns;
    const tall = (z1 - z0 - 2 * stile - (rows - 1) * bar) / rows;
    sketch.prism(slab(at(-half), at(-half + stile), 2), z0, z1, colour);
    sketch.prism(slab(at(half - stile), at(half), 2), z0, z1, colour);
    for (let row = 0; row <= rows; row++) {
      const low = row ? z0 + stile + row * tall + (row - 1) * bar : z0;
      sketch.prism(slab(at(-half + stile), at(half - stile), 2), low, low + (row && row < rows ? bar : stile), colour);
    }
    for (let column = 0; column < columns; column++) {
      const left = -half + stile + column * (wide + bar);
      for (let row = 0; row < rows; row++) {
        const low = z0 + stile + row * (tall + bar);
        sketch.pane(at(left), at(left + wide), low, low + tall, rgb("#a9cdf0"), 0.22);
        if (column) sketch.prism(slab(at(left - bar), at(left), 2), low, low + tall, colour);
      }
    }
  } else if (opening.type === "window" || opening.motion === "slide") {
    const frame = rgb(opening.inactiveColor ?? "#dfe9f3");
    const bar = 4;
    sketch.prism(slab(at(-half), at(-half + bar), 3), z0, z1, frame);
    sketch.prism(slab(at(half - bar), at(half), 3), z0, z1, frame);
    if (opening.motion === "slide") sketch.prism(slab(at(-bar / 2), at(bar / 2), 3), z0, z1, frame);
    sketch.prism(slab(at(-half + bar), at(half - bar), 3), z0, z0 + bar, frame);
    sketch.toned(tone, () => sketch.prism(slab(at(-half + bar), at(half - bar), 3), z1 - bar, z1, frame));
    sketch.pane(at(-half + bar), at(half - bar), z0 + bar, z1 - bar, textured(rgb("#a9cdf0"), opening.hammered && "hammered"), 0.22, opening.hammered ? sketch.rippled : sketch.clear);
  } else {
    sketch.prism(slab(at(-half), at(half), 2), z0, z1, rgb(opening.inactiveColor ?? "#cfd4da"), solid ? 1 : 0.55);
  }
  if (cover && position < 100) {
    sketch.toned(tone, () => sketch.prism(slab(at(-half, shutterOffset), at(half, shutterOffset), 1.5), z1 - ((z1 - z0) * (100 - position)) / 100, z1, rgb("#8793a1"), solid ? 1 : 0.92));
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
  return { long, u, half, at: (d, out = 0) => [wall.x1 + u[0] * d - u[1] * out, wall.y1 + u[1] * d + u[0] * out] };
}

function columnsOf(wall) {
  const { u, half, at } = trace(wall);
  const reach = (value) => (value - (u[0] ? wall.x1 : wall.y1)) / (u[0] || u[1]);
  return (wall.columns ?? []).map(({ side, from, to }) => {
    const out = side === "right" ? 1 : -1;
    const [a, b] = [reach(from), reach(to)];
    const [[x1, y1], [x2, y2]] = [at(a + COLUMN / 2, out * (half + COLUMN / 2)), at(b - COLUMN / 2, out * (half + COLUMN / 2))];
    const ring = [at(a, out * half), at(b, out * half), at(b, out * (half + COLUMN)), at(a, out * (half + COLUMN))];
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

const crown = ({ eave, ridge, from, to }) => {
  const middle = (from + to) / 2;
  const slope = (ridge - eave) / (middle - from);
  return { middle, slope, at: (y) => ridge - Math.abs(y - middle) * slope };
};

function buildWall(sketch, wall, openings, height, { alpha = 1, outward, pitch, closed = false, scale = height, cuts = [] } = {}) {
  const { long, u, half, at } = trace(wall);
  if (!long) return;
  const tall = wall.height ?? height;
  const holes = holesIn(wall, openings, scale);
  const colour = rgb(WALL);
  const masonry = wall.indoors ? colour : wall.brick ? textured(rgb(wall.brick), "brick") : BRICK;
  const cover = outward && closed ? masonry : colour;
  const reach = (value) => (value - (u[0] ? wall.x1 : wall.y1)) / (u[0] || u[1]);
  const finishes = (wall.finishes ?? []).map(({ side, color, from, to, top = Infinity, texture }) => {
    const ends = [from === undefined ? -Infinity : reach(from), to === undefined ? Infinity : reach(to)].sort((p, q) => p - q);
    return { side: WALL_SIDES.indexOf(side), ends, top, colour: textured(rgb(color), texture) };
  });
  const roof = pitch && crown(pitch);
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
        sketch.face([[...at(a, out), low], [...at(b, out), low], [...at(b, out), high], [...at(a, out), high]], normal, match?.colour ?? colour, match ? Math.max(alpha, FINISH_OPACITY) : alpha);
      }
    }
  };
  const topped = (ring) => ring.map((p) => [...p, roof ? roof.at(p[1]) + (closed ? ROOF_GRIP : 0) : tall]);
  const box = (from, to, z0, z1, open) => {
    const stops = [from, ...cuts.filter((cut) => cut > from + 0.01 && cut < to - 0.01), to];
    stops.slice(1).forEach((stop, i, { length }) => block(stops[i], stop, z0, z1, [open, i > 0 && 3, i < length - 1 && 1]));
  };
  const block = (from, to, z0, z1, open) => {
    if (to - from < 0.01 || z1 - z0 < 0.01) return;
    const base = slab(at(from), at(to), half);
    const front = outward && (outward[0] * -u[1] + outward[1] * u[0] > 0 ? 0 : 2);
    const outside = [front, closed || from < 0 ? 3 : front, closed || to > long ? 1 : front];
    const brick = (i) => outward && outside.includes(i);
    const special = [0, 2].filter((i) => !brick(i) && finishes.some(({ side }) => side === i));
    const sides = [0, 1, 2, 3].map((i) => (open.includes(i) || special.includes(i) ? null : brick(i) ? (wall.shared && i === front ? CUT : masonry) : (i % 2 && finishes.find(({ side }) => side === i)?.colour) || colour));
    const top = z1 === tall ? topped(base) : base.map((p) => [...p, z1]);
    sketch.solid(base.map((p) => [...p, z0]), top, colour, { alpha, lines: !!roof, sides, cover });
    for (const index of special) finished(index, from, to, z0, z1);
  };
  const rise = (from, to, z0) => {
    const ridge = roof && u[1] ? (roof.middle - wall.y1) / u[1] : from;
    if (ridge > from && ridge < to) [[from, ridge, 1], [ridge, to, 3]].forEach(([a, b, open]) => box(a, b, z0, tall, open));
    else box(from, to, z0, tall);
  };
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
  const cheeks = ({ opening, from, to, z0, z1 }) => {
    const out = outward[0] * -u[1] + outward[1] * u[0] > 0 ? 1 : -1;
    const middle = (from + to) / 2;
    for (const [a, b] of [[from, middle - opening.slit / 2], [middle + opening.slit / 2, to]]) {
      sketch.prism([at(a, out * SLIT_DEPTH), at(b, out * SLIT_DEPTH), at(b, out * half), at(a, out * half)], z0, z1, masonry, alpha, false);
    }
  };
  const line = ({ opening: { lining }, z0, z1 }) => {
    const out = outward[0] * -u[1] + outward[1] * u[0] > 0 ? 1 : -1;
    const [a, b] = [reach(lining.from), reach(lining.to)];
    sketch.prism([at(a, -out * SLIT_DEPTH), at(b, -out * SLIT_DEPTH), at(b, -out * half), at(a, -out * half)], z0, z1, textured(rgb(lining.color), lining.texture), alpha, false);
  };
  for (const { ring } of columnsOf(wall)) {
    const skin = outward ? masonry : colour;
    sketch.solid(ring.map((p) => [...p, 0]), topped(ring), colour, { alpha, lines: !!roof, sides: [null, skin, skin, skin], cover });
  }
  const { cove } = wall;
  if (cove && !closed) {
    const [from, to] = [reach(cove.from), reach(cove.to)];
    const ring = [at(from, half), at(to, half), at(to, half + cove.depth), at(from, half + cove.depth)];
    for (const light of cove.lights) {
      const [x, y] = at(reach(light), half + cove.depth / 2);
      sketch.prism(circle(4).map(([a, b]) => [x + a - 4, y + b - 4]), cove.low - 0.4, cove.low, rgb("#f7f2e2"));
    }
    sketch.solid(ring.map((p) => [...p, cove.low]), ring.map((p) => [...p, tall]), colour, { alpha, sides: [null] });
  }
  const overlap = alpha < 1 ? 0 : 0.1;
  const tuck = outward ? CORNER_TUCK : 0;
  const stops = [tuck - half, ...holes.flatMap((hole) => [hole.from, hole.to]), long + half - tuck];
  for (let i = 0; i < stops.length; i += 2) rise(stops[i], stops[i + 1], 0);
  for (const hole of holes) {
    box(hole.from - overlap, hole.to + overlap, 0, hole.z0);
    rise(hole.from - overlap, hole.to + overlap, hole.z1);
    if (hole.opening.slit && outward) cheeks(hole);
    if (hole.opening.lining && outward) line(hole);
  }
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
        sketch.edge([...a, block.tall], [...b, block.tall], [0, 0, 1], normal);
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

function solidWalls(floor, { base = 0, height, inner = height, states, fixed = false, always = false }) {
  const openings = floor.openings ?? [];
  const walls = (floor.walls ?? []).filter((wall) => trace(wall).long);
  const outwards = new Map(walls.map((wall) => [wall, outwardOf(walls)(wall)]));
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
  const sloping = new Map(walls.map((wall) => [wall, fixed || outwards.get(wall) ? [] : rampsOf(wall)]));
  const between = (wall) => {
    const planes = new Map([...sloping].filter(([other]) => other !== wall && (meets(other, wall) || meets(wall, other))).flatMap(([, ramps]) => ramps.map(({ outer, plane }) => [outer, plane])));
    return [...planes].flatMap(([outer, plane]) => {
      const reach = [[wall.x1, wall.y1], [wall.x2, wall.y2]].map(([x, y]) => plane[0] * x + plane[1] * y + plane[2]);
      const sides = [...sloping].filter(([other, ramps]) => other !== wall && ramps.some((ramp) => ramp.outer === outer) && (meets(other, wall) || meets(wall, other)));
      return sides.length > 1 && Math.abs(reach[0] - reach[1]) < 1 && reach[0] < RAMP ? [{ outer, plane, cuts: [] }] : [];
    });
  };
  const built = walls.map((wall) => {
    const outward = outwards.get(wall);
    const ramps = fixed || outward ? [] : [...sloping.get(wall), ...between(wall)];
    const reach = wall.height ?? (outward ? height : inner);
    const tall = floor.pitch ? Math.max(...[wall.y1, wall.y2, Math.min(Math.max(wall.y1, wall.y2), Math.max(Math.min(wall.y1, wall.y2), crown(floor.pitch).middle))].map(crown(floor.pitch).at)) : reach;
    const owned = holesIn(wall, openings, floor.wallHeight).map(({ opening }) => opening);
    const sketch = new Sketch();
    sketch.base = base;
    buildWall(sketch, wall, openings, reach, { outward, pitch: floor.pitch, closed: fixed, scale: floor.wallHeight, cuts: ramps.flatMap(({ cuts }) => cuts).sort((p, q) => p - q) });
    for (const opening of owned) buildOpening(sketch, opening, floor.wallHeight, states, true);
    return { sketch, tall, owned, outward, fixed, always, ramps, reveal: fixed ? undefined : wall.reveal };
  });
  const sketches = new Map(walls.map((wall, i) => [wall, built[i].sketch]));
  return built.map((wall) => ({ ...wall, ramps: wall.ramps.map(({ outer, plane }) => ({ outer: sketches.get(outer), plane })) }));
}

const drawn = new WeakMap();
const PREPARE_DELAY = 600;
const PREPARE_PAUSE = 25;
const PREPARE_MS = 6;
const UPRIGHT = DETAILS - 1;
const GRAINED = new Set(["wood", "birch"]);

function grainOf(bottom, top, grain, angle = 0) {
  if (grain !== undefined) return Math.round((((((grain + angle) % 180) + 180) % 180) / 180) * UPRIGHT) % UPRIGHT;
  const edges = [[bottom[0], top[0]], ...bottom.map((p, i) => [p, bottom[(i + 1) % bottom.length]])].map(([p, q]) => q.map((v, k) => v - p[k]));
  const [x, y, z] = edges.reduce((a, b) => (Math.hypot(...b) > Math.hypot(...a) ? b : a));
  return Math.abs(z) > Math.hypot(x, y) ? UPRIGHT : Math.round((((Math.atan2(y, x) + Math.PI) % Math.PI) / Math.PI) * UPRIGHT) % UPRIGHT;
}

function pieceOf(piece, states, symbols) {
  const model = symbols[piece.type];
  if (!model || piece.flat) return undefined;
  const state = activity(states[piece.entity]);
  const on = state !== undefined && !IDLE.has(state);
  if (drawn.get(piece)?.on === on) return drawn.get(piece).own;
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
  const build = () => {
    for (const part of modelParts(model, piece.taper)) {
      const texture = part.texture ?? (part.color || on ? undefined : piece.texture);
      const base = part.color ? rgb(part.color) : colour;
      if (part.quads) {
        own.mesh(part.points.map(place), part.quads, textured(base, texture));
        continue;
      }
      const bottom = part.bottom.map(place);
      const top = part.top.map(place).map(([x, y, z]) => [x + leanX, y + leanY, z]);
      own.solid(bottom, top, textured(base, texture, GRAINED.has(texture) ? grainOf(bottom, top, part.grain, piece.angle) : 0), { alpha: part.alpha, lines: !part.hidden && !part.plain, sides: part.plain && part.bottom.map(() => null), concave: part.concave, back: part.back, lining: piece.lining && rgb(piece.lining) });
      if (part.mirror) own.mirror(top, [-s, c, 0]);
    }
  };
  own.toned(on && piece.activeColor ? [...colour, 1] : undefined, () => own.pick("furniture", piece, build));
  return own;
}

function furnish(sketch, floor, states, symbols, { active, outside, veilFor }) {
  for (const area of floor.areas ?? []) {
    sketch.floor(area.points.map((p) => [p.x, p.y]), textured(rgb(area.color ?? "#777"), area.texture));
  }
  for (const piece of floor.furniture ?? []) {
    const own = (piece.outside !== true || outside) && pieceOf(piece, states, symbols);
    if (own) (active && piece.reveal ? veilFor(piece.reveal) : sketch).append(own, active);
  }
}

const symbolsOf = (config) => ({ ...Object.fromEntries(Object.entries(config.symbols ?? {}).map(([k, v]) => [k, v.model3d]).filter(([, v]) => v)), ...MODELS });

export function prepare(config, states) {
  const symbols = symbolsOf(config);
  const waiting = (config.floors ?? []).flatMap((floor) => floor.furniture ?? []);
  const next = () => {
    const end = performance.now() + PREPARE_MS;
    while (waiting.length && performance.now() < end) pieceOf(waiting.shift(), states, symbols);
    if (waiting.length) setTimeout(next, PREPARE_PAUSE);
  };
  setTimeout(next, PREPARE_DELAY);
}

function buildRoof(sketch, { pitch, sides: [left, right], overhang, thickness, courses, panels }, alpha) {
  const { middle, slope, at } = crown(pitch);
  const run = middle - pitch.from + overhang;
  const slice = (x0, x1, side, near, far, low, high) => {
    const ring = [[near, low], [far, low], [far, high], [near, high]].map(([out, [a, b]]) => [middle + side * out, at(middle + out) + (out === near ? a : b)]);
    return [x0, x1].map((x) => ring.map(([y, z]) => [x, y, z]));
  };
  for (const side of [-1, 1]) {
    for (let i = 0; i < courses; i++) {
      const [near, far] = [i, i + 1].map((step) => (run * step) / courses);
      const [start, end] = slice(left, right, side, near, far, [0, 0], [thickness, thickness + 3]);
      sketch.solid(start, end, textured(rgb(i % 2 ? TILE.odd : TILE.even), "roof", i + (side > 0 ? DETAILS / 2 : 0)), { alpha, lines: i === courses - 1 });
    }
  }
  const { ridge } = pitch;
  const cap = [[middle - 11, ridge + thickness - 6], [middle + 11, ridge + thickness - 6], [middle + 6, ridge + thickness + 6], [middle - 6, ridge + thickness + 6]];
  sketch.solid(cap.map(([y, z]) => [left, y, z]), cap.map(([y, z]) => [right, y, z]), rgb(TILE.ridge), { alpha });
  if (!panels) return;
  const flat = 1 / Math.hypot(1, slope);
  for (let row = 0; row < panels.rows; row++) {
    for (let column = 0; column < panels.columns; column++) {
      const x = panels.x + column * (panels.width + panels.gap);
      const down = panels.top + row * (panels.height + panels.gap);
      const plate = (rim, low, high, colour) => {
        const [start, end] = slice(x + rim, x + panels.width - rim, 1, (down + rim) * flat, (down + panels.height - rim) * flat, [thickness + low, thickness + low], [thickness + high, thickness + high]);
        sketch.solid(start, end, rgb(colour), { lines: rim === 0 });
      };
      plate(0, 7, 11, "#0f1114");
      plate(2.5, 11, 11.3, "#1c2430");
    }
  }
}

export function storeysOf(floors, floor) {
  if (floor.whole) return { base: 0, below: floors.filter((f) => f.base !== undefined) };
  const base = floor.base ?? 0;
  return { base, below: floors.filter((f) => f.base < base) };
}

export function buildHouse(config, floor, states) {
  const sketch = new Sketch();
  const symbols = symbolsOf(config);
  const { base, below } = storeysOf(config.floors ?? [], floor);
  const wallHeight = config.wallHeight ?? 60;
  const height = floor.height ?? wallHeight;
  const storeys = [...below.map((storey) => ({ storey, at: storey.base - base })), { storey: floor, at: 0, active: true }]
    .map((entry) => ({ ...entry, storey: { ...entry.storey, wallHeight } }));
  const enter = ({ at }) => Object.assign(sketch, { base: at, order: 0 });
  const veils = new Map();
  const veilFor = (reveal, seeThrough = false) => {
    const key = JSON.stringify([reveal, seeThrough]);
    if (!veils.has(key)) veils.set(key, { reveal, seeThrough, sketch: new Sketch() });
    return veils.get(key).sketch;
  };
  for (const entry of storeys) {
    enter(entry);
    furnish(sketch, entry.storey, states, symbols, { active: entry.active, outside: !entry.active || floor.whole, veilFor });
  }
  sketch.furnished = { vertices: sketch.opaque.count, faces: sketch.clear.centres.length };
  const walls = [];
  for (const entry of storeys) {
    const { storey, at, active } = entry;
    const { pitch } = storey;
    const own = storey.walls ?? [];
    const openings = storey.openings ?? [];
    const clear = active || floor.whole;
    const reach = active ? wallHeight : storey.storey + STOREY_OVERLAP;
    enter(entry);
    if (clear) {
      for (const opening of openings) buildOpening(active && opening.reveal ? veilFor(opening.reveal, true) : sketch, opening, wallHeight, states);
      for (const wall of own) buildWall(sketch, wall, openings, reach, { alpha: config.wallOpacity ?? 1, pitch });
    }
    if (!pitch) outlineWalls(sketch, [...own, ...own.flatMap(columnsOf)], reach);
    const solid = solidWalls(storey, { base: at, height: reach, inner: active ? reach : storey.storey - 1, states, fixed: !active, always: !clear });
    if (!clear) for (const wall of solid) sketch.edges.append(wall.sketch.edges);
    walls.push(...solid);
  }
  if (floor.roof) {
    const shell = new Sketch();
    for (const [target, alpha] of [[sketch, SEE_THROUGH], [shell, 1]]) {
      target.base = floor.roof.base;
      buildRoof(target, floor.roof, alpha);
    }
    walls.push({ sketch: shell, tall: height, owned: [], fixed: true, always: false });
  }
  const around = (walls) => {
    const extent = (start, end, side) => walls.flatMap((w) => [w[start], w[end]].map((v) => v + (side * (w.thickness ?? 8)) / 2));
    return walls.length
      ? [Math.min(...extent("x1", "x2", -1)), Math.max(...extent("x1", "x2", 1)), Math.min(...extent("y1", "y2", -1)), Math.max(...extent("y1", "y2", 1))]
      : [0, config.width, 0, config.height];
  };
  const box = around(storeys.flatMap(({ storey }) => storey.walls ?? []));
  const core = around((floor.whole ? storeys.at(-2)?.storey : floor)?.walls ?? []);
  const low = Math.min(...storeys.map(({ at }) => at));
  for (const veil of veils.values()) sketch.picks.push(...veil.sketch.picks);
  return { sketch, walls, veils: [...veils.values()], height, low, tall: height - low, box, centre: [(core[0] + core[1]) / 2, (core[2] + core[3]) / 2, height / 2], radius: Math.hypot(box[1] - box[0], box[3] - box[2]) / 2 + 3 };
}
