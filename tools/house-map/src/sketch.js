import { BufferAttribute, BufferGeometry, Float32BufferAttribute, InstancedBufferGeometry, InstancedInterleavedBuffer, InterleavedBufferAttribute, ShapeUtils, Vector2 } from "three";

const UP = [0, 0, 1];
const PLAIN = [0, 0, 0, 0];
const STILL = [0, 0];
const QUAD = [[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]];

const paint = document.createElement("canvas").getContext("2d", { willReadFrequently: true });
const colours = new Map();
export function rgb(css) {
  if (!colours.has(css)) {
    paint.fillStyle = "#9e9e9e";
    paint.fillStyle = css;
    paint.fillRect(0, 0, 1, 1);
    colours.set(css, [...paint.getImageData(0, 0, 1, 1).data].slice(0, 3).map((v) => v / 255));
  }
  return colours.get(css);
}

const TEXTURES = ["plain", "wallpaper", "brick", "roof", "planks", "wood", "concrete", "tiles", "herringbone", "fabric", "cladding", "birch", "bitumen", "hammered", "cut", "ridge", "ribbed", "frosted", "shingles", "brick-top", "inner-top", "shaft", "bay", "glow", "bright", "shutter", "stone", "quartz", "slate", "ash", "doormat", "wide-tiles", "digit"];
const FROSTED = TEXTURES.indexOf("frosted");
export const GLOW = TEXTURES.indexOf("glow");
export const DIGIT = TEXTURES.indexOf("digit");
export const BRIGHT = TEXTURES.indexOf("bright");
export const DETAILS = 128;
export const TILE_SIZE = 90;
export const BRICK_COURSE = 6.5;
export const SLAT = 3.8;
export const TILE_ROW = 965 % TILE_SIZE;
export const textured = (colour, name, detail = 0) => Object.assign([...colour], { weave: TEXTURES.indexOf(name || "plain") + detail / DETAILS });

const [SOFT, HARD, CUT_ONLY] = [0, 1, 2];
const upright = ([, , z]) => Math.abs(z) < 0.3;
const SEAMS = Object.fromEntries(Object.entries({
  roof: { size: 20, on: ([, , z]) => z > 0.3 },
  ridge: { size: 40, on: () => true },
  shingles: { size: 17.857, on: ([, , z]) => z > 0.3, from: (row) => 387 - (17.857 / 2) * (row % 2) },
  cladding: { size: 14.6, on: upright, from: () => 1043.2, along: ([x, y]) => x + y },
  bitumen: { size: 100, on: ([, , z]) => z > 0.3 },
  shutter: { size: SLAT, on: upright, from: (phase, base) => (phase / DETAILS) * SLAT - base, along: ([, , z]) => z },
}).map(([name, seam]) => [TEXTURES.indexOf(name), { from: () => 0, along: ([x]) => x, ...seam }]));

const minus = (a, b) => a.map((v, k) => v - b[k]);
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const unit = (v) => v.map((n) => n / (Math.hypot(...v) || 1));

const slanted = (bottom, top) => {
  const low = bottom[0][2];
  if (bottom.some(([, , z]) => Math.abs(z - low) > 0.01) || top.some(([, , z]) => z - low < 0.01)) return undefined;
  const drifts = top.map(([x, y, z], i) => [(x - bottom[i][0]) / (z - low), (y - bottom[i][1]) / (z - low)]);
  return drifts.some(([x, y]) => Math.hypot(x, y) > 0.001) ? new Map(top.map((p, i) => [p, drifts[i]])) : undefined;
};

const STEEP = { across: 2, up: 8 };
const between = (a, b, z) => a.map((v, k) => v + ((b[k] - v) * (z - a[2])) / (b[2] - a[2]));

const sideways = (bottom, top) => bottom.every(([, , z], i) => Math.abs(z - top[i][2]) < 0.01) && bottom.some((p, i) => {
  const [x, y, z] = minus(bottom[(i + 1) % bottom.length], p);
  return Math.hypot(x, y) > STEEP.across && Math.abs(z) > STEEP.up;
});

const layersOf = (bottom, top) => {
  const levels = [...new Set(bottom.map(([, , z]) => Number(z.toFixed(2))))].sort((a, b) => a - b);
  const [ax, ay] = unit([bottom[0][1] - top[0][1], top[0][0] - bottom[0][0], 0]);
  return levels.slice(1).flatMap((high, i) => {
    const low = levels[i];
    const crossing = bottom.flatMap((p, k) => {
      const next = (k + 1) % bottom.length;
      if (Math.min(p[2], bottom[next][2]) > low + 0.02 || Math.max(p[2], bottom[next][2]) < high - 0.02 || Math.abs(p[2] - bottom[next][2]) < 0.02) return [];
      const [lower, upper] = [low, high].map((z) => [bottom, top].map((ring) => [...between(ring[k], ring[next], z).slice(0, 2), z]));
      const middle = lower[0].map((v, axis) => v + upper[0][axis]);
      return [{ lower, upper, place: middle[0] * ax + middle[1] * ay }];
    }).sort((a, b) => a.place - b.place);
    const quad = (a, b) => [a[0], b[0], b[1], a[1]];
    return crossing.flatMap((left, k) => (k % 2 || !crossing[k + 1] ? [] : [[quad(left.lower, crossing[k + 1].lower), quad(left.upper, crossing[k + 1].upper)]]));
  });
};

export const triangles = (points) => ShapeUtils.triangulateShape(points.map(([x, y]) => new Vector2(x, y)), []);

const LAYER = 2e-7;
const UNDERSIDE = -0.96;

class Stream {
  constructor(size, moving = []) {
    Object.assign(this, { size, moving, parts: [], loose: [], packed: 0 });
  }

  get count() {
    return (this.packed + this.loose.length) / this.size;
  }

  push(...values) {
    this.loose.push(...values);
  }

  add(data, shift) {
    this.parts.push({ data, shift });
    this.packed += data.length;
  }

  append(other, shift = 0) {
    if (this.loose.length) this.add(Float32Array.from(this.loose), 0);
    this.loose = [];
    if (other.count) this.add(other.pack(), shift);
  }

  pack() {
    if (!this.loose.length && this.parts.length === 1 && !this.parts[0].shift) return this.parts[0].data;
    const { loose, moving, parts, size } = this;
    const all = new Float32Array(this.packed + loose.length);
    let at = 0;
    for (const { data, shift } of [...parts, { data: loose, shift: 0 }]) {
      all.set(data, at);
      if (shift) for (const first of moving) for (let i = at + first; i < at + data.length; i += size) all[i] += shift;
      at += data.length;
    }
    Object.assign(this, { parts: [{ data: all, shift: 0 }], loose: [], packed: all.length });
    return all;
  }
}

const ATTRIBUTES = ["position", "normal", "color", "bias", "foot", "weave", "drift", "limb"];
export const HANGING = -1;
export const SHADOWLESS = 0.25;

class Faces {
  constructor(channels) {
    Object.assign(this, {
      position: new Stream(3, [2]), normal: new Stream(3), color: new Stream(channels), bias: new Stream(1, [0]), foot: new Stream(1, [0]), weave: new Stream(1), drift: new Stream(2), limb: new Stream(1), centres: [],
    });
  }

  get count() {
    return this.bias.count;
  }

  append(other, order, lift) {
    const first = this.count;
    const shifts = { position: lift, foot: lift, bias: order * LAYER };
    for (const name of ATTRIBUTES) this[name].append(other[name], shifts[name]);
    for (const { centre: [x, y, z], ...entry } of other.centres) this.centres.push({ ...entry, centre: [x, y, z + lift], first: first + entry.first });
  }

  geometry() {
    const geometry = new BufferGeometry();
    for (const name of ATTRIBUTES) geometry.setAttribute(name, new BufferAttribute(this[name].pack(), this[name].size));
    return geometry;
  }
}

const INK_LAYOUT = [["from", 3], ["to", 3], ["left", 3], ["right", 3], ["hard", 1], ["tone", 4], ["drift", 4], ["limb", 1], ["foot", 1]];
const INK_STRIDE = INK_LAYOUT.reduce((sum, [, size]) => sum + size, 0);

export class Sketch {
  constructor() {
    this.opaque = new Faces(4);
    this.clear = new Faces(4);
    this.rippled = new Faces(3);
    this.front = new Faces(4);
    this.main = this.opaque;
    this.edges = new Stream(INK_STRIDE, [2, 5, INK_STRIDE - 1]);
    this.picks = [];
    this.mirrors = [];
    this.tone = PLAIN;
    this.order = 0;
    this.base = 0;
    this.limb = 0;
  }

  append(other) {
    for (const name of ["opaque", "clear", "rippled", "front"]) this[name].append(other[name], this.order, this.base);
    this.edges.append(other.edges, this.base);
    this.picks.push(...other.picks.map((pick) => ({ ...pick, lift: (pick.lift ?? 0) + this.base })));
    this.mirrors.push(...other.mirrors.map((mirror) => ({ ...mirror, corners: mirror.corners.map(([x, y, z]) => [x, y, z + this.base]), bias: mirror.bias + this.order * LAYER })));
    this.order += other.order;
  }

  over(build) {
    this.main = this.front;
    build();
    this.main = this.opaque;
  }

  swinging(limb, build) {
    const was = this.limb;
    this.limb = limb;
    build();
    this.limb = was;
  }

  toned(tone, build) {
    this.tone = tone ?? PLAIN;
    build();
    this.tone = PLAIN;
  }

  pick(kind, ref, build) {
    this.caught = [];
    build();
    if (this.caught.length) {
      const geometry = new BufferGeometry().setAttribute("position", new Float32BufferAttribute(this.caught, 3));
      this.picks.push({ kind, ref, geometry });
    }
    this.caught = undefined;
  }

  driftOf(point) {
    return this.drifts?.get(point) ?? STILL;
  }

  raised([x, y, z]) {
    return [x, y, z + this.base];
  }

  face(flat, normal, colour, alpha = 1, shading = normal, faces = colour.weave === FROSTED ? this.rippled : alpha < 1 ? this.clear : this.main) {
    if (normal[2] < UNDERSIDE) return;
    const points = flat.map((p) => this.raised(p));
    const drifts = flat.map((p) => this.driftOf(p));
    const first = faces.count;
    const foot = this.foot === undefined ? Math.min(...points.map((p) => p[2])) : this.foot + this.base;
    for (let i = 1; i + 1 < points.length; i++) {
      const [a, b, c] = [points[0], points[i], points[i + 1]];
      const order = dot(cross(minus(b, a), minus(c, a)), normal) < 0 ? [0, i + 1, i] : [0, i, i + 1];
      this.caught?.push(...order.flatMap((k) => points[k]));
      if (alpha === 0) continue;
      for (const k of order) {
        faces.position.push(...points[k]);
        faces.normal.push(...shading);
        faces.color.push(...(faces === this.rippled ? QUAD[k] : [...colour, alpha]));
        faces.bias.push(this.order * LAYER);
        faces.foot.push(foot);
        faces.weave.push(colour.weave ?? 0);
        faces.drift.push(...drifts[k]);
        faces.limb.push(this.limb);
      }
    }
    if (alpha > 0 && faces === this.clear) {
      const centre = [0, 1, 2].map((k) => points.reduce((sum, p) => sum + p[k], 0) / points.length);
      faces.centres.push({ centre, limb: this.limb, first, count: faces.count - first });
    }
  }

  seams(points, normal, { weave = 0 }) {
    const seam = SEAMS[Math.floor(weave)];
    if (!seam?.on(normal)) return;
    const { size, along } = seam;
    const from = seam.from(Math.round((weave % 1) * DETAILS), this.base);
    const places = points.map((p) => (along(p) - from) / size);
    for (let line = Math.floor(Math.min(...places)) + 1; line < Math.max(...places) - 0.01; line++) {
      if (line - Math.min(...places) < 0.01) continue;
      const ends = points.flatMap((p, i) => {
        const next = (i + 1) % points.length;
        const [a, b] = [places[i] - line, places[next] - line];
        return a < 0 !== b < 0 ? [p.map((v, k) => v + ((points[next][k] - v) * a) / (a - b))] : [];
      });
      if (ends.length === 2) this.stroke(...ends, normal, normal, HARD, Math.min(ends[0][2], ends[1][2]));
    }
  }

  stroke(from, to, left, right, hard, foot) {
    this.edges.push(...this.raised(from), ...this.raised(to), ...left, ...right, hard, ...this.tone, ...this.driftOf(from), ...this.driftOf(to), this.limb, foot + this.base);
  }

  cutline(from, to, foot) {
    this.stroke(from, to, UP, UP, CUT_ONLY, foot);
  }

  edge(from, to, left, right, foot = this.foot ?? Math.min(from[2], to[2])) {
    const parts = this.stride && from[2] !== to[2] ? Math.ceil(Math.hypot(to[0] - from[0], to[1] - from[1]) / this.stride) : 1;
    if (parts > 1) {
      const at = (i) => from.map((v, k) => v + ((to[k] - v) * i) / parts);
      for (let i = 0; i < parts; i++) this.edge(at(i), at(i + 1), left, right, foot);
      return;
    }
    this.stroke(from, to, left, right, dot(left, right) < 0.8 ? HARD : SOFT, foot);
  }

  solid(bottom, top, colour, { alpha = 1, lines = true, concave = false, lining, sides, open = false, back = false, cover = colour, foot = Math.min(...bottom.map((p) => p[2])) } = {}) {
    const next = (i) => (i + 1) % bottom.length;
    const cap = unit(top.reduce((sum, p, i) => sum.map((v, k) => v + cross(p, top[next(i)])[k]), [0, 0, 0]));
    if (top.reduce((sum, p, i) => sum + dot(minus(p, bottom[i]), cap), 0) < 0) {
      const { length } = bottom;
      this.solid([...bottom].reverse(), [...top].reverse(), colour, { alpha, lines, concave, lining, cover, open, back, foot, sides: sides && bottom.map((_, i) => sides[(2 * length - 2 - i) % length]) });
      return;
    }
    if (alpha === 1 && !lining && !open && !sides?.includes(null) && sideways(bottom, top)) {
      this.layered(bottom, top, colour, { lines, cover, cap });
      return;
    }
    this.order++;
    this.foot = foot;
    this.drifts = slanted(bottom, top);
    const normals = bottom.map((p, i) => unit(cross(minus(top[next(i)], p), minus(top[i], bottom[next(i)]))));
    if (lines) {
      bottom.forEach((p, i) => {
        this.edge(top[i], top[next(i)], cap, normals[i]);
        this.edge(p, bottom[next(i)], cap.map((n) => -n), normals[i]);
        this.edge(p, top[i], normals[(i + bottom.length - 1) % bottom.length], normals[i]);
      });
    }
    const main = cap.map(Math.abs).indexOf(Math.max(...cap.map(Math.abs)));
    const plane = [(main + 1) % 3, (main + 2) % 3];
    if (cap[main] < 0) plane.reverse();
    const end = (points, normal) => {
      if (concave) for (const corner of triangles(top.map((p) => plane.map((k) => p[k])))) this.face(corner.map((i) => points[i]), normal, cover, alpha);
      else this.face(points, normal, cover, alpha);
    };
    if (!open && (concave || !lining)) {
      end(top, cap);
      this.seams(top, cap, cover);
    }
    if (back) end(bottom, cap.map((n) => -n));
    bottom.forEach((p, i) => {
      const side = [p, bottom[next(i)], top[next(i)], top[i]];
      if (sides?.[i] !== null) {
        this.face(side, normals[i], sides?.[i] ?? colour, alpha);
        this.seams(side, normals[i], sides?.[i] ?? colour);
      }
      if (lining) this.face(side, normals[i].map((n) => -n), lining, alpha);
    });
    this.foot = undefined;
    this.drifts = undefined;
  }

  layered(bottom, top, colour, { lines, cover, cap }) {
    const { order } = this;
    for (const [lower, upper] of layersOf(bottom, top)) {
      this.order = order;
      this.solid(lower, upper, colour, { lines: false, sides: [cover, colour, cover, colour] });
      if (!lines) continue;
      this.drifts = slanted(lower, upper);
      upper.forEach((p, i) => this.cutline(p, upper[(i + 1) % 4], lower[0][2]));
    }
    this.order = order + 1;
    if (!lines) return;
    const normals = bottom.map((p, i) => unit(cross(minus(bottom[(i + 1) % bottom.length], p), minus(top[i], p))));
    bottom.forEach((p, i) => {
      const next = (i + 1) % bottom.length;
      this.drifts = undefined;
      this.edge(p, top[i], normals[(i + bottom.length - 1) % bottom.length], normals[i]);
      for (const [ring, out] of [[top, cap], [bottom, cap.map((n) => -n)]]) {
        const [low, high] = ring[i][2] < ring[next][2] ? [ring[i], ring[next]] : [ring[next], ring[i]];
        this.drifts = slanted([low], [high]);
        this.edge(ring[i], ring[next], out, normals[i]);
      }
    });
    this.drifts = undefined;
  }

  mesh(points, quads, colour, buried, drift) {
    this.order++;
    if (drift) this.drifts = { get: () => drift };
    const raised = points.map((p) => this.raised(p));
    const foot = Math.min(...raised.map((p) => p[2]));
    const normals = quads.map(([a, b, c, d]) => unit(cross(minus(points[c], points[a]), minus(points[d], points[b]))));
    const smooth = points.map(() => [0, 0, 0]);
    quads.forEach((quad, i) => quad.forEach((k) => { smooth[k] = smooth[k].map((v, axis) => v + normals[i][axis]); }));
    const seen = normals.map((normal, i) => !buried?.[i] && normal[2] >= UNDERSIDE);
    const sides = new Map();
    quads.forEach((quad, i) => {
      if (seen[i]) for (const k of [0, 1, 2, 0, 2, 3].map((corner) => quad[corner])) {
        this.caught?.push(...raised[k]);
        this.main.position.push(...raised[k]);
        this.main.normal.push(...unit(smooth[k]));
        this.main.color.push(...colour, 1);
        this.main.bias.push(this.order * LAYER);
        this.main.foot.push(foot);
        this.main.weave.push(colour.weave ?? 0);
        this.main.drift.push(...(drift ?? STILL));
        this.main.limb.push(this.limb);
      }
      quad.forEach((from, k) => {
        const to = quad[(k + 1) % 4];
        const other = sides.get(`${to} ${from}`);
        if (other === undefined) sides.set(`${from} ${to}`, i);
        else if (seen[i] || seen[other]) this.edge(points[from], points[to], normals[other], normals[i]);
      });
    });
    this.drifts = undefined;
  }

  mirror(corners, normal) {
    this.order++;
    this.mirrors.push({ corners: corners.map((p) => this.raised(p)), normal, bias: this.order * LAYER });
  }

  prism(base, z0, z1, colour, alpha = 1, lines = true) {
    this.solid(base.map((p) => [...p, z0]), base.map((p) => [...p, z1]), colour, { alpha, lines });
  }

  pane(a, b, z0, z1, colour, alpha, faces = this.clear) {
    this.order++;
    const points = [[...a, z0], [...b, z0], [...b, z1], [...a, z1]];
    const normal = unit(cross(minus(points[1], points[0]), UP));
    for (const side of [normal, normal.map((n) => -n)]) this.face(points, side, colour, alpha, UP, faces);
  }

  floor(points, colour) {
    this.order++;
    for (const level of [-0.3, 0]) for (const corner of triangles(points)) this.face(corner.map((i) => [...points[i], level]), UP, colour);
  }

  edgeGeometry() {
    const geometry = new InstancedBufferGeometry();
    geometry.setAttribute("corner", new Float32BufferAttribute([0, -1, 0, 1, 1, 1, 1, -1], 2));
    geometry.setIndex([0, 1, 2, 0, 2, 3]);
    const buffer = new InstancedInterleavedBuffer(this.edges.pack(), INK_STRIDE);
    let offset = 0;
    for (const [name, size] of INK_LAYOUT) {
      geometry.setAttribute(name, new InterleavedBufferAttribute(buffer, size, offset));
      offset += size;
    }
    geometry.instanceCount = this.edges.count;
    return geometry;
  }
}
