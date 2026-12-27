import { rgb, textured } from "./sketch.js";

const PLASTERED = rgb("#dcdddb");
const INNER_BRICK = rgb("#d3d0c7");
const SHAFT = rgb("#3b3a37");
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

export function sectionOf(wall, { u, half, long }, outward, masonry) {
  const turned = Math.abs(u[1]) > 0.5;
  const thick = 2 * half;
  const low = (turned ? wall.x1 : wall.y1) - half;
  const origin = turned ? wall.y1 : wall.x1;
  if (wall.frame) return frames[wall.frame]({ turned, low, thick, start: origin - half, end: origin + long + half, bricks: wall.bricks });
  if (outward) {
    const far = outward[turned ? 0 : 1] > 0;
    const leaf = Math.min(LEAF, thick * NARROW);
    const outer = wall.shared ? INNER_BRICK : masonry;
    const [near, away] = far ? [INNER_BRICK, outer] : [outer, INNER_BRICK];
    const kind = (colour) => (colour === INNER_BRICK ? "inner-top" : "brick-top");
    return [
      strip(placed(kind(near), near, turned, low), 0, leaf),
      strip(placed("shaft", SHAFT, turned, low + leaf, { size: thick - 2 * leaf }), leaf, thick - leaf),
      strip(placed(kind(away), away, turned, low + thick - leaf, { far: true, size: leaf }), thick - leaf, thick),
    ];
  }
  if (thick < THINNEST || long < thick) return [strip(PLASTERED, 0, thick)];
  const count = Math.round(thick / LEAF);
  return Array.from({ length: count }, (_, i) => strip(placed("inner-top", INNER_BRICK, turned, low + (i * thick) / count, { size: i }), (i * thick) / count, ((i + 1) * thick) / count));
}

export const pierTop = (ring, masonry, outward) => {
  const turned = Math.abs(outward[0]) > 0.5;
  const across = ring.map((p) => p[turned ? 0 : 1]);
  const [low, high] = [Math.min(...across), Math.max(...across)];
  return placed("brick-top", masonry, turned, low, { far: outward[turned ? 0 : 1] > 0, size: high - low });
};
