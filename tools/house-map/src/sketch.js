import { BufferGeometry, Float32BufferAttribute, InstancedBufferGeometry, InstancedInterleavedBuffer, InterleavedBufferAttribute, ShapeUtils, Vector2 } from "three";

const UP = [0, 0, 1];
const PLAIN = [0, 0, 0, 0];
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

const TEXTURES = ["plain", "wallpaper", "brick", "roof", "planks", "wood", "concrete", "tiles", "herringbone", "fabric", "cladding", "birch", "bitumen", "hammered"];
export const DETAILS = 64;
export const textured = (colour, name, detail = 0) => Object.assign([...colour], { weave: TEXTURES.indexOf(name || "plain") + detail / DETAILS });

const minus = (a, b) => a.map((v, k) => v - b[k]);
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const unit = (v) => v.map((n) => n / (Math.hypot(...v) || 1));

export const triangles = (points) => ShapeUtils.triangulateShape(points.map(([x, y]) => new Vector2(x, y)), []);

const LAYER = 2e-7;

class Faces {
  constructor(channels) {
    this.channels = channels;
    this.position = [];
    this.normal = [];
    this.color = [];
    this.bias = [];
    this.foot = [];
    this.weave = [];
    this.centres = [];
  }

  append(other, order) {
    const first = this.bias.length;
    for (const name of ["position", "normal", "color", "foot", "weave"]) for (const value of other[name]) this[name].push(value);
    for (const value of other.bias) this.bias.push(value + order * LAYER);
    for (const entry of other.centres) this.centres.push({ ...entry, first: first + entry.first });
  }

  geometry() {
    const geometry = new BufferGeometry();
    for (const [name, size] of [["position", 3], ["normal", 3], ["color", this.channels], ["bias", 1], ["foot", 1], ["weave", 1]]) {
      geometry.setAttribute(name, new Float32BufferAttribute(this[name], size));
    }
    return geometry;
  }
}

export class Sketch {
  constructor() {
    this.opaque = new Faces(3);
    this.clear = new Faces(4);
    this.rippled = new Faces(3);
    this.front = new Faces(3);
    this.main = this.opaque;
    this.edges = [];
    this.picks = [];
    this.mirrors = [];
    this.tone = PLAIN;
    this.order = 0;
    this.base = 0;
  }

  append(other) {
    this.opaque.append(other.opaque, this.order);
    this.clear.append(other.clear, this.order);
    this.rippled.append(other.rippled, this.order);
    this.front.append(other.front, this.order);
    for (const value of other.edges) this.edges.push(value);
    this.picks.push(...other.picks);
    this.mirrors.push(...other.mirrors.map((mirror) => ({ ...mirror, bias: mirror.bias + this.order * LAYER })));
    this.order += other.order;
  }

  over(build) {
    this.main = this.front;
    build();
    this.main = this.opaque;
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

  raised([x, y, z]) {
    return [x, y, z + this.base];
  }

  face(flat, normal, colour, alpha = 1, shading = normal, faces = alpha < 1 ? this.clear : this.main) {
    const points = flat.map((p) => this.raised(p));
    const first = faces.bias.length;
    const foot = this.foot === undefined ? Math.min(...points.map((p) => p[2])) : this.foot + this.base;
    for (let i = 1; i + 1 < points.length; i++) {
      const [a, b, c] = [points[0], points[i], points[i + 1]];
      const order = dot(cross(minus(b, a), minus(c, a)), normal) < 0 ? [0, i + 1, i] : [0, i, i + 1];
      this.caught?.push(...order.flatMap((k) => points[k]));
      if (alpha === 0) continue;
      for (const k of order) {
        faces.position.push(...points[k]);
        faces.normal.push(...shading);
        faces.color.push(...(faces === this.rippled ? QUAD[k] : colour), ...(faces === this.clear ? [alpha] : []));
        faces.bias.push(this.order * LAYER);
        faces.foot.push(foot);
        faces.weave.push(colour.weave ?? 0);
      }
    }
    if (alpha > 0 && faces === this.clear) {
      const centre = [0, 1, 2].map((k) => points.reduce((sum, p) => sum + p[k], 0) / points.length);
      faces.centres.push({ centre, first, count: faces.bias.length - first });
    }
  }

  edge(from, to, left, right) {
    this.edges.push(...this.raised(from), ...this.raised(to), ...left, ...right, dot(left, right) < 0.8 ? 1 : 0, ...this.tone);
  }

  solid(bottom, top, colour, { alpha = 1, lines = true, concave = false, lining, sides, back = false, cover = colour } = {}) {
    const next = (i) => (i + 1) % bottom.length;
    const cap = unit(top.reduce((sum, p, i) => sum.map((v, k) => v + cross(p, top[next(i)])[k]), [0, 0, 0]));
    if (top.reduce((sum, p, i) => sum + dot(minus(p, bottom[i]), cap), 0) < 0) {
      const { length } = bottom;
      this.solid([...bottom].reverse(), [...top].reverse(), colour, { alpha, lines, concave, lining, cover, back, sides: sides && bottom.map((_, i) => sides[(2 * length - 2 - i) % length]) });
      return;
    }
    this.order++;
    this.foot = Math.min(...bottom.map((p) => p[2]));
    const normals = bottom.map((p, i) => unit(cross(minus(bottom[next(i)], p), minus(top[i], p))));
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
    if (concave || !lining) end(top, cap);
    if (back) end(bottom, cap.map((n) => -n));
    bottom.forEach((p, i) => {
      const side = [p, bottom[next(i)], top[next(i)], top[i]];
      if (sides?.[i] !== null) this.face(side, normals[i], sides?.[i] ?? colour, alpha);
      if (lining) this.face(side, normals[i].map((n) => -n), lining, alpha);
    });
    this.foot = undefined;
  }

  mesh(points, quads, colour) {
    this.order++;
    const raised = points.map((p) => this.raised(p));
    const foot = Math.min(...raised.map((p) => p[2]));
    const normals = quads.map(([a, b, c, d]) => unit(cross(minus(points[c], points[a]), minus(points[d], points[b]))));
    const smooth = points.map(() => [0, 0, 0]);
    quads.forEach((quad, i) => quad.forEach((k) => { smooth[k] = smooth[k].map((v, axis) => v + normals[i][axis]); }));
    const sides = new Map();
    quads.forEach((quad, i) => {
      for (const k of [0, 1, 2, 0, 2, 3].map((corner) => quad[corner])) {
        this.caught?.push(...raised[k]);
        this.main.position.push(...raised[k]);
        this.main.normal.push(...unit(smooth[k]));
        this.main.color.push(...colour);
        this.main.bias.push(this.order * LAYER);
        this.main.foot.push(foot);
        this.main.weave.push(colour.weave ?? 0);
      }
      quad.forEach((from, k) => {
        const to = quad[(k + 1) % 4];
        const other = sides.get(`${to} ${from}`);
        if (other) this.edge(points[from], points[to], other, normals[i]);
        else sides.set(`${from} ${to}`, normals[i]);
      });
    });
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
    const layout = [["from", 3], ["to", 3], ["left", 3], ["right", 3], ["hard", 1], ["tone", 4]];
    const stride = layout.reduce((sum, [, size]) => sum + size, 0);
    const buffer = new InstancedInterleavedBuffer(new Float32Array(this.edges), stride);
    let offset = 0;
    for (const [name, size] of layout) {
      geometry.setAttribute(name, new InterleavedBufferAttribute(buffer, size, offset));
      offset += size;
    }
    geometry.instanceCount = this.edges.length / stride;
    return geometry;
  }
}
