import { rgb, textured } from "./sketch.js";

const PLASTERED = rgb("#dcdddb");
const INNER_BRICK = rgb("#d3d0c7");
const SHAFT = rgb("#3b3a37");
const SOOTED = { stack: rgb("#5e4a40"), inside: rgb("#7a756c") };
const GYPSUM = rgb("#ece9e2");
const WOOL = rgb("#a5945c");
const METAL = rgb("#aab4bd");
const BLOCK = rgb("#c4c3bd");
const MORTAR = rgb("#8f8d86");
const LEAF = 10;
const NARROW = 0.375;
const THINNEST = 7;
const BOARD = 1.25;
const STUD = { web: 0.9, flange: 5, thick: 0.5, lip: 1.2 };
const LONG_WALL = { from: 4, second: 24, every: 33.3 };
const SHOWER_WALL = [0, 21, 49, 78, 108];
const BLOCKS = { depth: 12, every: 62.5, joint: 0.6 };
export const PIPE_BAY = 4.5;
const DEEP = 400;
const FLUE = { shell: 10, party: 5 };
const CELL = 40;

const placed = (name, colour, turned, low, { far = false, size = 0 } = {}) => {
  const place = Math.round((((low % CELL) + CELL) % CELL) * 2) % (2 * CELL);
  return textured(colour, name, (place + 2 * CELL * (Number(turned) + 2 * Number(far) + 4 * Math.round(size))) / 32);
};

const bay = (turned, low, along) => {
  const place = Math.round((low % CELL) * 2) % (2 * CELL);
  return textured(SHAFT, "bay", (place + 2 * CELL * (Number(turned) + along % CELL)) / 32);
};

const strip = (tone, from, to, start = -Infinity, end = Infinity) => ({ tone, from, to, start, end });

const studs = (from, to, ends) => ends.flatMap((end) => [
  strip(METAL, from, to, end - STUD.web, end),
  strip(METAL, from, from + STUD.thick, end - STUD.flange, end),
  strip(METAL, to - STUD.thick, to, end - STUD.flange, end),
  strip(METAL, from, from + STUD.lip, end - STUD.flange, end - STUD.flange + STUD.thick),
  strip(METAL, to - STUD.lip, to, end - STUD.flange, end - STUD.flange + STUD.thick),
]);
const every = (start, end, step) => Array.from({ length: Math.ceil((end - start) / step) }, (_, i) => start + i * step);
const wool = textured(WOOL, "concrete");

const frames = {
  studs: ({ turned, low, thick, start, end, bricks }) => [
    strip(placed("inner-top", INNER_BRICK, turned, low), 0, thick, start, bricks),
    strip(wool, BOARD, thick - BOARD, bricks, end),
    strip(GYPSUM, 0, BOARD, bricks, end),
    strip(GYPSUM, thick - BOARD, thick, bricks, end),
    ...studs(BOARD, thick - BOARD, [bricks + LONG_WALL.from, ...every(bricks + LONG_WALL.second, end, LONG_WALL.every)]),
  ],
  pipes: ({ turned, low, thick, start, end }) => {
    const face = thick - BLOCKS.depth;
    const ends = SHOWER_WALL.map((back) => end - back);
    const [first, second] = ends;
    const pipes = Math.ceil(second / 2) * 2;
    return [
      strip(wool, BOARD, face, start, second),
      strip(bay(turned, low + BOARD, pipes), BOARD, face, second, first),
      strip(GYPSUM, 0, BOARD),
      ...every(start, end, BLOCKS.every).flatMap((place) => {
        const joint = place + BLOCKS.every - BLOCKS.joint;
        return [strip(textured(BLOCK, "concrete"), face, thick, place, joint), strip(MORTAR, face, thick, joint, place + BLOCKS.every)];
      }),
      ...studs(BOARD, face, ends),
    ];
  },
};

const leafOf = (thick) => Math.min(LEAF, thick * NARROW);
const boundsOf = (thick) => [0, leafOf(thick), thick - leafOf(thick), thick];
const facingOf = (wall, masonry) => (wall.shared ? INNER_BRICK : masonry);

export function cornerOf({ side, wins, thick, reach }) {
  const bounds = boundsOf(thick).map(reach);
  const layers = [0, 1, 2].map((i) => [bounds[i], bounds[i + 1]].sort((a, b) => side * (a - b)));
  return { side, limits: layers.map(([near, far]) => (wins ? far : near)) };
}

export function sectionOf(wall, { u, half, long }, outward, masonry) {
  const turned = Math.abs(u[1]) > 0.5;
  const thick = 2 * half;
  const low = (turned ? wall.x1 : wall.y1) - half;
  const origin = turned ? wall.y1 : wall.x1;
  if (wall.frame) return frames[wall.frame]({ turned, low, thick, start: origin - half, end: origin + long + half, bricks: wall.bricks });
  if (outward) {
    const far = outward[turned ? 0 : 1] > 0;
    const leaf = leafOf(thick);
    const outer = facingOf(wall, masonry);
    const [near, away] = far ? [INNER_BRICK, outer] : [outer, INNER_BRICK];
    const kind = (colour) => (colour === INNER_BRICK ? "inner-top" : "brick-top");
    return [
      strip(placed(kind(near), near, turned, low), 0, leaf),
      strip(textured(SHAFT, "shaft"), leaf, thick - leaf),
      strip(placed(kind(away), away, turned, low + thick - leaf, { far: true, size: leaf }), thick - leaf, thick),
    ];
  }
  if (thick < THINNEST || long < thick) return [strip(PLASTERED, 0, thick)];
  const count = Math.round(thick / LEAF);
  return Array.from({ length: count }, (_, i) => strip(placed("inner-top", INNER_BRICK, turned, low + (i * thick) / count, { size: i }), (i * thick) / count, ((i + 1) * thick) / count));
}

const CLOSED = { beside: 10, above: 7 };

export function solidsOf(wall, { u, half, long }, { base, tall, holes, corners, outward, masonry }) {
  const turned = Math.abs(u[1]) > 0.5;
  const [origin, middle] = turned ? [wall.y1, wall.x1] : [wall.x1, wall.y1];
  const away = outward[turned ? 0 : 1] > 0 ? 1 : -1;
  const bounds = boundsOf(2 * half);
  const solid = (layer, from, to, low, high, colour) => {
    const across = [layer, layer + 1].map((i) => middle + away * (half - bounds[i])).sort((a, b) => a - b);
    const along = [origin + from, origin + to];
    const [xs, ys] = turned ? [across, along] : [along, across];
    return { from: [xs[0], ys[0], base + low], to: [xs[1], ys[1], base + high], colour };
  };
  const end = (layer, side, open) => corners.find((corner) => corner.side === side)?.limits[layer] ?? open;
  return [
    ...[0, 2].map((layer) => solid(layer, end(layer, -1, -half), end(layer, 1, long + half), 0, tall, layer ? INNER_BRICK : facingOf(wall, masonry))),
    ...holes.map(({ from, to, z0, z1 }) => solid(1, from - CLOSED.beside, to + CLOSED.beside, z0, z1 + CLOSED.above, INNER_BRICK)),
  ];
}

const shellOf = ({ x, y, w, h, flue }) => {
  const [left, right, top, bottom] = [x - w / 2, x + w / 2, y - h / 2, y + h / 2];
  const { shell, party } = FLUE;
  if (flue === "inside") return { bricks: [[left - shell, top, left, bottom], [right, top, right + shell, bottom], [left, top - shell, right, top], [left, bottom, right, bottom + shell]], hollow: [left, top, right, bottom] };
  const [x0, x1] = [left + (flue === "left" ? party : shell), right - (flue === "right" ? party : shell)];
  const [y0, y1] = [top + shell, bottom - shell];
  return { bricks: [[left, top, x0, bottom], [x1, top, right, bottom], [x0, top, x1, y0], [x0, y1, x1, bottom]], hollow: [x0, y0, x1, y1] };
};

export function stackSolids(piece, base, flue) {
  const { bricks, hollow } = shellOf(piece);
  const [inside, low] = [piece.flue === "inside", base + piece.elevation.from];
  const solid = ([x0, y0, x1, y1], from, to) => ({ from: [x0, y0, from], to: [x1, y1, to], colour: inside ? SOOTED.inside : SOOTED.stack, flue });
  return [...bricks.map((box) => solid(box, inside ? low : low - DEEP, low + piece.height3d)), ...(inside ? [solid(hollow, low - 1, low)] : [])];
}

export function stackTop(piece, masonry, flue) {
  const { bricks, hollow } = shellOf(piece);
  const tops = bricks.map((box, i) => ({ tone: placed("brick-top", masonry, i < 2, box[i < 2 ? 0 : 1]), box }));
  return [...(piece.flue === "inside" ? [] : tops), { tone: textured(SHAFT, "shaft", flue), box: hollow }].map(({ tone, box: [a, b, c, d] }) => ({ tone, ring: [[a, b], [c, b], [c, d], [a, d]] }));
}

export const pierTop = (ring, masonry, outward) => {
  const turned = Math.abs(outward[0]) > 0.5;
  const across = ring.map((p) => p[turned ? 0 : 1]);
  const [low, high] = [Math.min(...across), Math.max(...across)];
  return placed("brick-top", masonry, turned, low, { far: outward[turned ? 0 : 1] > 0, size: high - low });
};
