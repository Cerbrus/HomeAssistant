import {
  Box3, BufferGeometry, Color, ColorManagement, DataTexture, DirectionalLight, DoubleSide, Float32BufferAttribute, FloatType, FramebufferTexture, Group, HemisphereLight, LinearSRGBColorSpace, Matrix4, Mesh, MeshBasicMaterial, MeshLambertMaterial, NoBlending,
  OrthographicCamera, Plane, Raycaster, RGBAFormat, RedFormat, Scene, ShaderMaterial, Vector2, Vector3, Vector4, WebGLRenderTarget, WebGLRenderer,
} from "three";
import { RAMP, inside } from "./house.js";
import { BRICK_COURSE, BRIGHT, DETAILS, DIGIT, GLOW, SLAT, Sketch, TILE_ROW, TILE_SIZE, rgb } from "./sketch.js";
import { LIGHT_VERTEX, Lighting, lightFragment } from "./light.js";
import { LIMB, Swinging } from "./swing.js";
import { PIPE_BAY } from "./section.js";

ColorManagement.enabled = false;

const PLAN = new Matrix4().makeBasis(new Vector3(1, 0, 0), new Vector3(0, 0, 1), new Vector3(0, 1, 0));
const LINE_WIDTH = 1.3;
const SIDE_LIGHT = { bright: 0.85, dark: 0.63 };
const TOP_LIGHT = 0.26;
const CROP = 0.5;
const CROP_MS = 350;
const LIGHT_MS = 600;
const DRESS_MS = 500;
const IDLE_MS = 500;
const SHARP_MS = 200;
const MOVING_PIXELS = 1.8e6;
const COMPILE_POLL_MS = 50;
const COMPILE_LIMIT_MS = 20000;
const HIDDEN_DEPTH = 45;
const DOOR_REACH = 100;
const HANDLE_REACH = 9;
const HANDLE_PIXELS = { mouse: 11, touch: 22 };
const HANDLE_SIZE = 9;
const PROBE = 64;
const CHANGED = 10;
const ENOUGH = 12;
const PIT_LID = -0.5;
const FAR_AWAY = 5000;
const GLASS_REACH = 5;
const MOST_RAMPS = 4;
const REVEAL = Math.cos(Math.PI / 4);
const CORNER = new Vector3();
const GLASS = "vec3(0.663, 0.804, 0.941)";

const INK_VERTEX = `
attribute vec2 corner; attribute vec3 from; attribute vec3 to; attribute vec3 left; attribute vec3 right; attribute float hard; attribute vec4 tone; attribute vec4 drift; attribute float foot;
uniform vec3 ink; uniform vec2 pixel; uniform float crop;
varying vec3 colour;
${LIMB}
void main() {
  float crop = capOf(crop, foot);
  colour = mix(mix(ink, tone.rgb, tone.a), HOVERED, hoverOf());
  vec4 near = vec4(0.0, 0.0, 1.2, 0.0);
  vec4 a = projectionMatrix * (modelViewMatrix * vec4(moved(vec3(from.xy - drift.xy * max(from.z - crop, 0.0), min(from.z, crop))), 1.0) + near);
  vec4 b = projectionMatrix * (modelViewMatrix * vec4(moved(vec3(to.xy - drift.zw * max(to.z - crop, 0.0), min(to.z, crop))), 1.0) + near);
  float l = (modelViewMatrix * vec4(spun(left), 0.0)).z;
  float r = (modelViewMatrix * vec4(spun(right), 0.0)).z;
  bool shown = foot < crop && (hard < 1.5 || min(from.z, to.z) >= crop) && max(l, r) > 0.001 && (hard > 0.5 || min(l, r) <= 0.001);
  vec2 along = (b.xy - a.xy) / pixel;
  float size = length(along);
  vec2 unit = size > 0.001 ? along / size : vec2(1.0, 0.0);
  vec2 shift = (vec2(-unit.y, unit.x) * corner.y + unit * (corner.x * 2.0 - 1.0) * 0.5) * pixel;
  gl_Position = shown ? mix(a, b, corner.x) + vec4(shift, 0.0, 0.0) : vec4(2.0, 2.0, 2.0, 1.0);
}`;
const INK_FRAGMENT = `
varying vec3 colour;
void main() { gl_FragColor = vec4(colour, 1.0); }`;

const WIRE_VERTEX = `
attribute vec3 color; attribute float foot; attribute vec2 drift;
uniform float crop;
varying vec3 tint;
${LIMB}
void main() {
  float crop = capOf(crop, foot);
  tint = mix(color, HOVERED, hoverOf());
  gl_Position = projectionMatrix * modelViewMatrix * vec4(moved(vec3(position.xy - drift * max(position.z - crop, 0.0), min(position.z, crop))), 1.0);
  if (foot >= crop) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
}`;
const WIRE_FRAGMENT = `
uniform vec3 ink; varying vec3 tint;
void main() { gl_FragColor = vec4(mix(tint, ink, 0.4), 0.55); }`;

const NOISE_SIZE = 256;
const speck = (x, y) => {
  const fract = (v) => v - Math.floor(v);
  const [a, b] = [x, y].map((v) => fract(v * 0.1031));
  const shift = a * (b + 33.33) + b * (a + 33.33) + a * (a + 33.33);
  return fract((a + b + 2 * shift) * (a + shift));
};
const NOISE_MAP = { value: new DataTexture(Float32Array.from({ length: NOISE_SIZE ** 2 }, (_, i) => speck(i % NOISE_SIZE, Math.floor(i / NOISE_SIZE))), NOISE_SIZE, NOISE_SIZE, RedFormat, FloatType) };
NOISE_MAP.value.needsUpdate = true;

const mapOf = (solids) => {
  const width = Math.max(1, solids.length);
  const map = new DataTexture(new Float32Array(12 * width), width, 3, RGBAFormat, FloatType);
  solids.forEach(({ from, to, colour, flue = 0 }, i) => [from, to, [...colour, flue]].forEach((texel, row) => map.image.data.set(texel, 4 * (row * width + i))));
  map.needsUpdate = true;
  return map;
};

const NOISE = `
uniform highp sampler2D noise;
float speck(vec2 at) {
  vec3 mixed = fract(vec3(at.xyx) * 0.1031);
  mixed += dot(mixed, mixed.yzx + 33.33);
  return fract((mixed.x + mixed.y) * mixed.z);
}
float grain(vec2 at) {
  vec2 cell = floor(at);
  vec2 f = fract(at);
  vec2 blend = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
  ivec2 low = ivec2(cell) & ${NOISE_SIZE - 1};
  ivec2 high = (low + 1) & ${NOISE_SIZE - 1};
  vec2 near = vec2(texelFetch(noise, low, 0).r, texelFetch(noise, ivec2(high.x, low.y), 0).r);
  vec2 far = vec2(texelFetch(noise, ivec2(low.x, high.y), 0).r, texelFetch(noise, high, 0).r);
  vec2 along = mix(near, far, blend.y);
  return mix(along.x, along.y, blend.x);
}
`;

const DRESSING = `
varying vec4 cloth; uniform float dressing; uniform vec3 gaze; uniform highp sampler2D solids;
${NOISE}float joint(float at, float size, float gap, float pixel) {
  float wide = max(gap, pixel);
  float edge = min(at, size - at);
  float line = (1.0 - smoothstep(0.5 * (wide - pixel), 0.5 * (wide + pixel), edge)) * gap / wide;
  return mix(line, gap / size, smoothstep(0.25, 0.6, pixel / size));
}
float wallpaper(vec2 at, float near) {
  float stains = grain(at * vec2(0.05, 0.035)) + 0.6 * grain(at * vec2(0.16, 0.11)) - 0.8;
  float threads = grain(at * vec2(1.1, 0.16)) + grain(at * vec2(0.3, 0.9)) - 1.0;
  return 1.0 + 0.1 * stains + 0.13 * near * threads;
}
vec3 clay(vec3 base, vec2 cell, vec2 at, float near, float course) {
  float fired = course > ${BRICK_COURSE + 1} ? 0.3 : 1.0;
  vec3 tone = base * (1.0 + near * (0.3 * fired * (speck(cell) - 0.5) + 0.12 * (grain(at * 0.7) - 0.5)));
  tone.r *= 1.0 + 0.1 * fired * near * (speck(cell + 47.0) - 0.5);
  return tone;
}
vec3 brick(vec3 base, vec2 at, vec2 pixel, float course) {
  float row = floor(at.y / course);
  float along = at.x / 22.0 + 0.5 * mod(row, 2.0);
  vec2 cell = vec2(floor(along), row);
  float lines = max(joint(fract(along) * 22.0, 22.0, 1.1, pixel.x), joint(fract(at.y / course) * course, course, 1.1, pixel.y));
  return mix(clay(base, cell, at, 1.0 - smoothstep(0.35, 0.9, pixel.y / course), course), vec3(0.6, 0.55, 0.5), 0.6 * lines);
}
struct Place { bool turned; bool far; float size; float low; vec2 at; vec2 pixel; };
Place placed(vec3 spot, vec4 pixels) {
  float code = floor(fract(cloth.w + 1e-4) * 4096.0);
  float flags = floor(code / 80.0);
  bool turned = mod(flags, 2.0) > 0.5;
  float offset = 0.5 * mod(code, 80.0);
  vec2 at = turned ? spot.yx : spot.xy;
  return Place(turned, mod(floor(0.5 * flags), 2.0) > 0.5, floor(0.25 * flags), floor((at.y - offset + 0.3) / 40.0) * 40.0 + offset, at, max(turned ? pixels.yx : pixels.xy, vec2(1e-4)));
}
vec3 bricktop(vec3 base, vec3 spot, vec4 pixels, float course) {
  Place place = placed(spot, pixels);
  float row = floor((spot.z - 0.1) / course);
  float along = (place.at.x + place.low + (place.far ? place.size : 0.0)) / 22.0 + 0.5 * mod(row + (place.far ? 0.0 : place.size), 2.0);
  float lines = joint(fract(along) * 22.0, 22.0, 1.1, place.pixel.x);
  if (!place.far && place.size > 0.5) lines = max(lines, joint(place.at.y - place.low, 40.0, 1.1, place.pixel.y));
  if (pixels.z > 1e-3) lines = max(lines, joint(fract(spot.z / course) * course, course, 1.1, pixels.z));
  float near = 1.0 - smoothstep(0.35, 0.9, max(place.pixel.x, place.pixel.y) / course);
  return mix(clay(base, vec2(floor(along), row), place.at, near, course), vec3(0.6, 0.55, 0.5), 0.6 * lines);
}
float gloom(float depth) {
  return 0.13 + 0.32 * exp(-depth / 22.0);
}
vec3 shaft(vec3 spot, vec4 pixels, float flue) {
  vec3 way = -mix(vec3(1e-4), gaze, step(1e-4, abs(gaze)));
  float reach = 400.0 / gaze.z;
  vec3 tone = vec3(0.9);
  vec3 side = vec3(0.0, 0.0, 1.0);
  int count = textureSize(solids, 0).x;
  for (int i = 0; i < count; i++) {
    vec4 bricks = texelFetch(solids, ivec2(i, 2), 0);
    if (bricks.a != flue) continue;
    vec3 a = (texelFetch(solids, ivec2(i, 0), 0).xyz - spot) / way;
    vec3 b = (texelFetch(solids, ivec2(i, 1), 0).xyz - spot) / way;
    vec3 enter = min(a, b);
    vec3 leave = max(a, b);
    float near = max(enter.x, max(enter.y, enter.z));
    if (near >= reach || min(leave.x, min(leave.y, leave.z)) <= max(near, 0.01)) continue;
    reach = max(near, 0.0);
    side = step(vec3(near), enter);
    tone = bricks.rgb;
  }
  vec3 at = spot + reach * way;
  float pixel = max(max(pixels.x, pixels.y), 1e-4);
  float course = tone.b > 0.35 ? 8.2 : ${BRICK_COURSE.toFixed(1)};
  vec3 top = clay(tone, floor(at.xy / 22.0), at.xy, 1.0 - smoothstep(0.35, 0.9, pixel / course), course);
  vec3 wall = brick(tone, vec2(side.x > 0.5 ? at.y : at.x, at.z), vec2(pixel), course);
  float light = 0.16 + 0.5 * exp((at.z - spot.z) / 25.0);
  return reach > 0.0 ? light * (side.z > 0.5 ? top * 0.8 : wall) : top;
}
vec3 bay(vec3 spot, vec4 pixels) {
  Place place = placed(spot, pixels);
  float code = floor(fract(cloth.w + 1e-4) * 4096.0);
  float start = 2.0 * floor(0.5 * floor(code / 80.0));
  vec2 down = place.turned ? -gaze.yx : -gaze.xy;
  vec2 at = vec2(place.at.x - start - 40.0 * floor((place.at.x - start + 4.0) / 40.0), place.at.y - place.low);
  float reach = max(0.0, down.y > 0.0 ? ${PIPE_BAY.toFixed(2)} - at.y : at.y) / max(abs(down.y), 1e-3);
  float speed = max(dot(down, down), 1e-6);
  vec3 near = vec3(0.0);
  bool sawn = false;
  for (int i = 0; i < 8; i++) {
    float order = float(i);
    float back = step(4.5, order);
    float column = order - 2.0 - 3.0 * back;
    vec3 pipe = i < 2 ? vec3(2.3 + 4.5 * order, 2.25, 2.2) : vec3(10.1 + 2.0 * column, 1.1 + 2.3 * back, 0.95);
    vec2 off = at - pipe.xy;
    float slant = dot(off, down);
    float gap = dot(off, off) - pipe.z * pipe.z;
    float hit = slant * slant - speed * gap;
    float travel = gap < 0.0 ? 0.0 : hit > 0.0 && slant < 0.0 ? (-slant - sqrt(hit)) / speed : 1e6;
    if (travel < reach && !sawn) {
      reach = travel;
      near = vec3(off, pipe.z);
      sawn = gap < 0.0;
    }
  }
  bool blue = near.z > 1.0;
  vec3 coat = near.z < 0.5 ? vec3(0.8, 0.79, 0.76) : blue ? vec3(0.13, 0.3, 0.72) : vec3(0.88, 0.83, 0.5);
  if (!sawn) return coat * (near.z < 0.5 ? 1.0 : 0.75 - 0.6 * dot(near.xy + reach * down, down) / (near.z * sqrt(speed))) * gloom(min(reach * gaze.z, 400.0));
  float wide = length(near.xy) / near.z;
  vec3 wires = near.x > 0.12 ? vec3(0.2, 0.36, 0.72) : near.y > 0.0 ? vec3(0.45, 0.28, 0.17) : vec3(0.35, 0.62, 0.25);
  if (blue) return wide > 0.5 ? coat : vec3(wide > 0.34 ? 0.92 : 0.1);
  return wide > 0.72 ? coat : wide < 0.55 ? wires : vec3(0.12);
}
vec3 pantiles(vec3 base, float x, float course, float pixel) {
  float near = 1.0 - smoothstep(0.2, 0.5, pixel / 20.0);
  float across = fract(x / 20.0);
  float bulge = smoothstep(0.0, 0.7, across) * (1.0 - smoothstep(0.86, 1.0, across));
  return base * (1.0 + near * (0.4 * (bulge - 0.58) + 0.16 * (speck(vec2(floor(x / 20.0), course)) - 0.5)));
}
float veins(vec2 at, float near) {
  float broad = grain(at * vec2(0.022, 0.28)) + 0.6 * grain(at * vec2(0.05, 0.7)) - 0.8;
  float fine = grain(at * vec2(0.09, 1.9)) - 0.5;
  return 0.16 * broad + 0.12 * near * fine;
}
vec3 planks(vec3 base, vec2 at, vec2 pixel) {
  float row = floor(at.x / 20.0);
  float along = at.y / 130.0 + speck(vec2(row, 3.0));
  vec2 cell = vec2(floor(along), row);
  float lines = max(joint(fract(at.x / 20.0) * 20.0, 20.0, 0.4, pixel.x), joint(fract(along) * 130.0, 130.0, 0.4, pixel.y));
  float near = clamp(1.3 - 1.4 * pixel.x, 0.0, 1.0);
  float tint = 0.1 * (speck(cell) - 0.5) * (1.0 - smoothstep(0.3, 0.6, pixel.x / 20.0));
  return base * (1.0 + tint + 0.55 * veins(vec2(at.y, at.x) + 53.0 * cell, near)) * (1.0 - 0.24 * lines);
}
vec3 wood(vec3 base, vec3 spot, float direction, float near, float strength) {
  float turn = direction * PI / ${DETAILS - 1}.0;
  vec2 along = vec2(cos(turn), sin(turn));
  vec2 at = direction > ${DETAILS - 1.5} ? vec2(spot.z, spot.x + spot.y) : vec2(dot(spot.xy, along), dot(spot.xy, vec2(-along.y, along.x)) + spot.z);
  return base * (1.0 + strength * veins(at, near));
}
float clouds(vec2 at) {
  return grain(at * 0.045) + 0.6 * grain(at * vec2(0.13, 0.1)) + 0.35 * grain(at * vec2(0.4, 0.3)) - 0.975;
}
vec3 tiles(vec3 base, vec2 at, vec2 pixel, vec3 grout, vec2 size) {
  vec2 part = fract(at / size) * size;
  float lines = max(joint(part.x, size.x, 0.5, pixel.x), joint(part.y, size.y, 0.5, pixel.y));
  float tint = 0.06 * (speck(floor(at / size)) - 0.5);
  return mix(base * (1.0 + tint + 0.13 * clouds(at + 31.0 * floor(at / size))), grout, 0.55 * lines);
}
vec3 herringbone(vec3 base, vec2 at, vec2 pixel) {
  vec2 turned = mat2(0.7071, 0.7071, -0.7071, 0.7071) * at / 7.0;
  vec2 cell = floor(turned);
  float place = mod(cell.x - cell.y, 8.0);
  bool level = place < 4.0;
  float along = level ? turned.x - cell.x + place : turned.y - cell.y + 7.0 - place;
  float across = level ? fract(turned.y) : fract(turned.x);
  float blur = max(pixel.x, pixel.y);
  float lines = max(joint(along * 7.0, 28.0, 0.4, blur), joint(across * 7.0, 7.0, 0.4, blur));
  vec2 id = level ? vec2(cell.x - place, cell.y) : vec2(cell.x, cell.y - 7.0 + place) + 91.0;
  return mix(base * (1.0 + 0.3 * (speck(id) - 0.5)), vec3(0.62, 0.62, 0.6), 0.7 * lines);
}
float fabric(vec2 at, float near) {
  return 1.0 + 0.05 * (grain(at * 0.07) + 0.6 * grain(at * 0.2) - 0.8) + 0.05 * near * (grain(at * vec2(1.7, 0.8)) + grain(at * vec2(0.8, 1.7)) - 1.0);
}
vec3 cladding(vec3 base, float x, float pixel) {
  float board = (x - 46.0) / 14.6;
  float line = joint(fract(board) * 14.6, 14.6, 1.3, pixel);
  return base * (1.0 + 0.14 * (speck(vec2(floor(board), 5.0)) - 0.5)) * (1.0 - 0.6 * line);
}
vec3 slats(vec3 base, float at, float pixel) {
  float part = fract(at);
  float line = joint(part * ${SLAT}, ${SLAT}, 0.35, pixel);
  return base * (1.0 - 0.13 * smoothstep(0.5, 1.0, part)) * (1.0 - 0.75 * line);
}
vec3 bitumen(vec3 base, vec2 at, vec2 pixel) {
  float blur = max(pixel.x, pixel.y);
  float fine = (speck(floor(at * 2.5)) - 0.5) * (1.0 - smoothstep(0.3, 0.7, blur));
  float coarse = (speck(floor(at * 0.8) + 19.0) - 0.5) * (1.0 - smoothstep(0.8, 2.0, blur));
  float seam = joint(fract(at.x / 100.0) * 100.0, 100.0, 1.2, pixel.x);
  return base * (1.0 + 0.5 * fine + 0.28 * coarse + 0.1 * clouds(at * 0.5)) * (1.0 - 0.4 * seam);
}
vec3 cut(vec3 base, vec2 at, vec2 pixel) {
  float along = (at.x + at.y) * 0.7071;
  return base * (1.0 + 0.04 * clouds(at)) * (1.0 - 0.42 * joint(fract(along / 16.0) * 16.0, 16.0, 1.6, max(pixel.x, pixel.y)));
}
vec3 ridge(vec3 base, float x, float pixel) {
  float near = 1.0 - smoothstep(0.2, 0.5, pixel / 40.0);
  float along = fract(x / 40.0);
  float tint = 0.26 * (along - 0.5) + 0.2 * (speck(vec2(floor(x / 40.0), 3.0)) - 0.5);
  return base * (1.0 + near * tint) * (1.0 - 0.5 * joint(along * 40.0, 40.0, 1.6, pixel));
}
vec3 ribbed(vec3 base, vec3 spot, float direction, bool lying, vec2 pixel) {
  float turn = direction * PI / ${DETAILS - 1}.0;
  float across = lying ? dot(spot.xy, vec2(-sin(turn), cos(turn))) : spot.z;
  return base * (1.0 - 0.6 * joint(fract(across / 0.8) * 0.8, 0.8, 0.32, lying ? max(pixel.x, pixel.y) : pixel.y));
}
vec3 shingles(vec3 base, float x, float row, float pixel) {
  float along = x / 17.857 + 0.5 * mod(row, 2.0);
  float tint = 0.24 * (speck(vec2(floor(along), row + 11.0)) - 0.5) * (1.0 - smoothstep(0.3, 0.6, pixel / 17.857));
  return base * (1.0 + tint) * (1.0 - 0.5 * joint(fract(along) * 17.857, 17.857, 0.3, pixel));
}
float net(vec2 at) {
  return 1.0 - smoothstep(0.02, 0.1, min(abs(grain(at) - 0.5), abs(grain(at * 1.7 + 13.0) - 0.5)));
}
vec3 stone(vec3 base, vec2 at, float near) {
  float patches = smoothstep(0.38, 0.62, 0.6 * grain(at * 0.09 + 5.0) + 0.4 * grain(at * 0.3 + 17.0));
  float flakes = smoothstep(0.62, 0.72, grain(at * 0.4 + 29.0)) * smoothstep(0.62, 0.7, grain(at * vec2(1.5, 2.1) + 3.0));
  return base * (1.0 + 0.35 * clouds(at)) + vec3(0.5, 0.47, 0.41) * (patches * mix(0.08, 0.42 * net(at * 2.6), near) + 0.4 * near * flakes);
}
vec3 quartz(vec3 base, vec2 at, float near) {
  float dust = step(0.86, speck(floor(at * 5.0))) * (0.4 + 0.6 * speck(floor(at * 5.0) + 23.0));
  vec2 cell = floor(at / 3.0);
  vec2 off = at / 3.0 - cell - 0.2 - 0.6 * vec2(speck(cell + 7.0), speck(cell + 71.0));
  float chip = step(0.7, speck(cell + 37.0)) * (1.0 - smoothstep(0.03, 0.05, length(off)));
  float haze = smoothstep(0.35, 0.7, grain(at * 0.28)) * net(at * 0.9);
  return base * (1.0 + 0.2 * clouds(at)) + vec3(0.6, 0.57, 0.52) * (mix(0.05, 0.28 * dust, near) + near * (0.1 * haze + 0.7 * chip));
}
vec3 slate(vec3 base, vec2 at, float near) {
  float pits = smoothstep(0.66, 0.8, grain(at * 0.9 + 41.0)) * smoothstep(0.45, 0.65, grain(at * 0.11 + 3.0));
  float worn = clouds(at * 1.6) + 0.5 * (grain(at * vec2(0.5, 0.75) + 11.0) - 0.5);
  return base * (1.0 + 0.42 * worn + 0.1 * near * (grain(at * 2.6) - 0.5)) * (1.0 - 0.35 * near * pits);
}
vec3 ash(vec3 base, vec2 at, float near) {
  float bend = 5.0 * grain(vec2(at.x * 0.055, at.y * 0.011)) + 1.2 * grain(vec2(at.x * 0.16 + 9.0, at.y * 0.03));
  float ridges = pow(0.5 + 0.5 * sin(2.0 * PI * (at.x * 0.3 + bend)), 5.0);
  float bold = smoothstep(0.42, 0.68, grain(vec2(at.x * 0.07 + 31.0, at.y * 0.006)));
  float pores = grain(vec2(at.x * 2.4, at.y * 0.09)) - 0.5;
  return base * (1.0 + 0.2 * near * pores) + vec3(0.03, 0.031, 0.033) * mix(0.25, ridges, near) * mix(0.25, 1.0, bold);
}
vec3 doormat(vec3 base, vec2 at, vec2 pixel) {
  float seen = 1.0 - smoothstep(0.35, 0.9, max(pixel.x, pixel.y));
  float wave = at.y / 1.9 + 0.55 * grain(at * vec2(0.6, 0.3)) + 0.13 * sin(at.x * 2.1 + 5.0 * grain(at * 0.2));
  float tufts = 0.5 + 0.5 * sin(2.0 * PI * wave) + 0.9 * (grain(at * vec2(1.6, 2.6)) - 0.5) + 0.5 * (grain(at * 5.0) - 0.5);
  return base * mix(1.0, mix(0.3, 1.75, smoothstep(0.25, 0.7, tufts)), seen);
}
const vec3 SEGMENT = vec3(0.85, 0.9, 0.96);
uniform ivec4 clock;
bool lit() {
  int segment = int(fract(cloth.w + 0.002) * ${DETAILS}.0);
  return segment > 27 || (clock[segment / 7] >> (segment % 7)) % 2 == 1;
}
vec3 dressed(vec3 base) {
  vec3 spot = cloth.xyz;
  vec4 spread = vec4(spot, spot.x + spot.y);
  vec4 across = dFdx(spread);
  vec4 down = dFdy(spread);
  vec4 pixels = sqrt(across * across + down * down);
  vec3 facing = cross(across.xyz, down.xyz);
  bool lying = abs(facing.z) > 0.7 * length(facing);
  float code = cloth.w + 0.002;
  int kind = int(code);
  float detail = floor(fract(code) * ${DETAILS}.0);
  if (kind == 0 || kind == ${GLOW} || kind == ${BRIGHT}) return base;
  vec2 at = lying ? spot.xy : vec2(spot.x + spot.y, spot.z);
  vec2 pixel = max(lying ? pixels.xy : pixels.wz, vec2(1e-4));
  float near = clamp(1.3 - 1.4 * max(pixel.x, pixel.y), 0.0, 1.0);
  if (kind == 1) return base * wallpaper(at, near);
  if (kind == 2 && lying) return base;
  if (kind == 2) return brick(base, at, pixel, ${BRICK_COURSE} + 0.1 * detail);
  if (kind == 21) return shaft(spot, pixels, detail);
  if (kind == 3) return pantiles(base, spot.x, detail, max(pixels.x, 1e-4));
  if (kind == 4) return planks(base, at, pixel);
  if (kind == 5 || kind == 11) return wood(base, spot, detail, near, kind == 5 ? 0.65 : 0.22);
  if (kind == 6) return base * (1.0 + 0.15 * clouds(at) + 0.06 * near * (grain(at * vec2(1.4, 0.25)) - 0.5));
  if (kind == 7) return tiles(base, at - vec2(detail, lying ? ${TILE_ROW}.0 : 0.0), pixel, lying ? base * 0.7 : vec3(0.72, 0.71, 0.68), vec2(${TILE_SIZE}.0));
  if (kind == 8) return lying ? base : herringbone(base, at, pixel);
  if (kind == 10) return cladding(base, spot.x + spot.y - 997.2, max(pixels.x, 1e-4));
  if (kind == 12) return lying ? bitumen(base, at, pixel) : base;
  if (kind == 14) return lying ? base : cut(base, at, pixel);
  if (kind == 15) return ridge(base, spot.x, max(pixels.x, 1e-4));
  if (kind == 16) return ribbed(base, spot, detail, lying, pixel);
  if (kind == 18) return shingles(base, spot.x - 387.0, detail, max(pixels.x, 1e-4));
  if (kind == 19 || kind == 20) return bricktop(base, spot, pixels, kind == 19 ? ${BRICK_COURSE.toFixed(1)} : 8.2);
  if (kind == 22) return bay(spot, pixels);
  if (kind == 25) return lying ? base : slats(base, spot.z / ${SLAT} - detail / ${DETAILS}.0, pixel.y);
  if (kind == ${DIGIT}) return lit() ? SEGMENT : base;
  if (kind == 26) return stone(base, at, near);
  if (kind == 27) return quartz(base, at, near);
  if (kind == 28) return slate(base, at, near);
  if (kind == 29) return ash(base, lying ? at : vec2(spot.x + spot.y, spot.z), near);
  if (kind == 30) return doormat(base, at, pixel);
  if (kind == 31) return tiles(base, at - vec2(detail, 0.0), pixel, base * 0.62, vec2(${TILE_SIZE}.0, 30.0));
  return base * fabric(at, near);
}`;

const RIPPLE_VERTEX = `
attribute float bias; attribute float foot; attribute float weave; attribute vec2 drift;
uniform float crop;
varying vec3 spot; varying vec2 part; varying float hammered; varying float frosted; varying float light;
${LIMB}
void main() {
  hammered = step(0.5, weave);
  frosted = step(16.5, weave);
  light = 0.93 + 0.07 * normal.x - 0.04 * normal.y;
  spot = position;
  part = color.xy;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(moved(vec3(position.xy - drift * max(position.z - crop, 0.0), min(position.z, crop))), 1.0);
  gl_Position.z -= bias;
  if (foot >= crop) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
}`;
const RIPPLE_FRAGMENT = `
uniform sampler2D behind; uniform vec2 size; uniform float scale; uniform float dressing; uniform vec3 sky;
varying vec3 spot; varying vec2 part; varying float hammered; varying float frosted; varying float light;
${NOISE}vec2 strokes(vec2 at) {
  vec2 one = mat2(0.83, 0.56, -0.56, 0.83) * at;
  vec2 two = mat2(0.42, -0.91, 0.91, 0.42) * at;
  vec2 curl = 0.6 * vec2(grain(one * 0.08), grain(two * 0.08 + 31.0)) + 0.6 * vec2(grain(two * 0.1 + 7.0), grain(one * 0.1 + 43.0)) + 0.25 * vec2(grain(one * 0.21 + 11.0), grain(two * 0.21 + 53.0));
  vec2 bent = at + 18.0 * curl;
  return vec2(bent.x * 0.95 + 0.35 * bent.y, bent.x * 1.9 - 0.8 * bent.y + 6.0 * grain(at * 0.3 + 71.0));
}
float relief(vec2 at, vec2 kept) {
  vec2 phase = strokes(at);
  float dents = kept.x * (1.3 * grain(at * 0.75) + 0.6 * grain(at * 1.6 + 17.0));
  float waves = kept.x * sin(phase.x) * (0.35 + 0.65 * grain(at * 0.16 + 3.0)) + kept.y * 0.2 * sin(phase.y) * grain(at * 0.25 + 17.0);
  return hammered > 0.5 ? dents : waves;
}
vec4 milky(vec2 here) {
  vec4 seen = textureLod(behind, here, 0.0);
#ifdef RIPPLED
  float turn = 6.2832 * fract(52.98 * fract(dot(gl_FragCoord.xy, vec2(0.06711, 0.00584))));
  vec4 spread = vec4(0.0);
  for (int i = 0; i < 24; i++) {
    float angle = turn + 2.39996 * float(i);
    spread += textureLod(behind, here + ${GLASS_REACH.toFixed(1)} * scale * sqrt((float(i) + 0.5) / 24.0) * vec2(cos(angle), sin(angle)) / size, 0.0) / 24.0;
  }
  seen = mix(seen, spread, dressing);
#endif
  return vec4(mix(seen.rgb, vec3(0.9, 0.91, 0.9) * sky, 0.55) * light, 1.0);
}
void main() {
  vec2 here = gl_FragCoord.xy / size;
  if (frosted > 0.5) {
    gl_FragColor = milky(here);
    return;
  }
  vec4 seen = vec4(0.0);
  float shine = 0.0;
#ifdef RIPPLED
  vec2 at = vec2(spot.x + spot.y, spot.z);
  vec2 kept = 1.0 - smoothstep(vec2(0.5), vec2(1.7), fwidth(strokes(at)));
  if (hammered > 0.5) kept = vec2(1.0 - smoothstep(0.4, 1.2, max(fwidth(at.x), fwidth(at.y))));
  float rise = relief(at, kept);
  vec2 slope = vec2(relief(at + vec2(0.3, 0.0), kept) - rise, relief(at + vec2(0.0, 0.3), kept) - rise) / 0.3;
  slope /= max(1.0, length(slope) / 1.6);
  vec2 shift = slope * 2.2 * scale;
  vec2 rim = (1.0 - abs(part)) / max(fwidth(part), vec2(1e-5));
  shift *= min(1.0, 0.65 * min(rim.x, rim.y) / max(length(shift), 1e-3));
  shift *= dressing;
  for (int i = 0; i < 5; i++) seen += textureLod(behind, here + shift / size * (0.6 + 0.2 * float(i)), 0.0) / 5.0;
  shine = dressing * clamp(0.1 * (slope.x + slope.y), -0.12, 0.18);
#else
  seen = textureLod(behind, here, 0.0);
#endif
  vec4 mixed = mix(seen, vec4(${GLASS} * sky, 1.0), 0.3);
  gl_FragColor = vec4(clamp(mixed.rgb + shine * mixed.a, 0.0, 1.0), mixed.a);
}`;

const MIRROR_VERTEX = `
uniform float bias; uniform float crop;
void main() {
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position.xy, min(position.z, crop), 1.0);
  gl_Position.z -= bias;
}`;
const MIRROR_FRAGMENT = `
uniform sampler2D seen; uniform vec4 frame;
void main() { gl_FragColor = vec4(texture2D(seen, (gl_FragCoord.xy - frame.xy) / frame.zw).rgb * 0.93 + 0.03, 1.0); }`;
const MIRROR_STEP = 64;
const SMALLEST_MIRROR = 8;

const PLAIN = { textured: false };
const UNCUT = { value: 1e6 };

const layered = (material, look, crop = UNCUT, ramps) => Object.assign(material, {
  onBeforeCompile(shader) {
    shader.vertexShader = shader.vertexShader
      .replace("void main() {", "attribute float bias; attribute float weave; varying vec4 cloth;\nvoid main() {")
      .replace("#include <project_vertex>", "#include <project_vertex>\ngl_Position.z -= bias;");
    if (look.textured) {
      Object.assign(shader.uniforms, { clock: look.clock, dressing: look.dressing, gaze: look.gaze, solids: look.solids, noise: NOISE_MAP });
      shader.fragmentShader = shader.fragmentShader
        .replace("void main() {", `${DRESSING}\nvoid main() {`)
        .replace("#include <color_fragment>", "#include <color_fragment>\ndiffuseColor.rgb = mix(diffuseColor.rgb, dressed(diffuseColor.rgb), dressing);");
    }
    Object.assign(shader.uniforms, look.light, look.swing);
    if (look.light) {
      const light = lightFragment(look.textured);
      shader.fragmentShader = shader.fragmentShader
        .replace("void main() {", `${light.declare}\nvoid main() {`)
        .replace("#include <opaque_fragment>", `${light.write}#include <opaque_fragment>`);
    }
    shader.uniforms.crop = crop;
    shader.vertexShader = shader.vertexShader
      .replace("void main() {", `attribute float foot; attribute vec2 drift; uniform float crop; ${LIGHT_VERTEX.declare}\n${LIMB}\nvoid main() {\nfloat crop = capOf(crop, foot);`)
      .replace("#include <beginnormal_vertex>", "#include <beginnormal_vertex>\nobjectNormal = spun(objectNormal);")
      .replace("#include <color_vertex>", material.vertexColors ? "#include <color_vertex>\nvColor.rgb = mix(vColor.rgb, HOVERED, hoverOf());" : "")
      .replace("#include <begin_vertex>", `#include <begin_vertex>\n${LIGHT_VERTEX.write}\ntransformed.xy -= drift * max(transformed.z - crop, 0.0);\ntransformed.z = min(transformed.z, crop);
cloth = vec4(transformed, hoverOf() > 0.9 ? ${BRIGHT}.0 : weave);
transformed = moved(transformed);
place = transformed;`)
      .replace("gl_Position.z -= bias;", "gl_Position.z -= bias;\nif (foot >= crop) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);");
    if (!ramps) return;
    Object.assign(shader.uniforms, ramps);
    shader.vertexShader = shader.vertexShader
      .replace("uniform float crop;", `uniform float crop; uniform vec3 plane[${MOST_RAMPS}]; uniform float low[${MOST_RAMPS}]; varying float above;`)
      .replace("transformed.z = min(transformed.z, crop);", `
float limit = crop;
for (int i = 0; i < ${MOST_RAMPS}; i++) limit = min(limit, mix(low[i], crop, clamp(dot(plane[i], vec3(position.xy, 1.0)) / ${RAMP.toFixed(1)}, 0.0, 1.0)));
transformed.z = min(transformed.z, limit);
lid = limit;
above = limit - foot;`);
    shader.fragmentShader = shader.fragmentShader.replace("void main() {", "varying float above;\nvoid main() {\nif (above <= 0.0) discard;");
  },
  customProgramCacheKey: () => `${ramps ? "ramped" : "cropped"} ${look.textured}`,
});

const lit = (...layers) => layered(new MeshLambertMaterial({ vertexColors: true, blending: NoBlending }), ...layers);
const glassy = (...layers) => layered(new MeshLambertMaterial({ vertexColors: true, transparent: true, depthWrite: false }), ...layers);
const masked = (...layers) => Object.assign(glassy(...layers), { colorWrite: false, depthWrite: true });
const overlay = (...layers) => layered(new MeshLambertMaterial({ vertexColors: true, transparent: true }), ...layers);
const drawn = (geometry, material, renderOrder) => Object.assign(new Mesh(geometry, material), { renderOrder, frustumCulled: false });

const world = ([x, y, z]) => new Vector3(x, z, y);

const lidOver = (pits) => {
  const [across, down] = [0, 1].map((k) => [-FAR_AWAY, ...pits.flatMap((pit) => [pit[k], pit[k + 2]]), FAR_AWAY].sort((a, b) => a - b));
  const corners = across.slice(1).flatMap((right, i) => down.slice(1).flatMap((bottom, j) => {
    const [left, top] = [across[i], down[j]];
    const [x, y] = [(left + right) / 2, (top + bottom) / 2];
    if (pits.some(([x0, y0, x1, y1]) => x > x0 && x < x1 && y > y0 && y < y1)) return [];
    return [[left, top], [right, top], [right, bottom], [left, top], [right, bottom], [left, bottom]].flatMap((corner) => [...corner, PIT_LID]);
  }));
  return new BufferGeometry().setAttribute("position", new Float32BufferAttribute(corners, 3));
};

const reaches = new WeakMap();
const reachOf = ({ geometry }) => {
  const { count } = geometry.drawRange;
  const known = reaches.get(geometry);
  if (known?.count === count) return known.box;
  const { position } = geometry.attributes;
  const box = new Box3();
  for (let i = Math.min(count, position.count) - 1; i >= 0; i--) box.expandByPoint(CORNER.fromBufferAttribute(position, i));
  reaches.set(geometry, { count, box });
  return box;
};

const compiled = async (gl) => {
  const fence = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
  const limit = performance.now() + COMPILE_LIMIT_MS;
  gl.flush();
  while (gl.clientWaitSync(fence, 0, 0) === gl.TIMEOUT_EXPIRED && performance.now() < limit) await new Promise((resolve) => setTimeout(resolve, COMPILE_POLL_MS));
  gl.deleteSync(fence);
};

export class View {
  constructor(canvas, redraw) {
    this.redraw = redraw;
    this.swinging = new Swinging();
    this.sightings = new Map();
    this.lid = drawn(new BufferGeometry(), new MeshBasicMaterial({ colorWrite: false, side: DoubleSide }), -1);
    this.lighting = new Lighting(this.swinging.uniforms);
    this.look = { clock: { value: [0, 0, 0, 0] }, textured: false, dressing: { value: 0 }, gaze: { value: new Vector3() }, solids: { value: mapOf([]) }, light: this.lighting.uniforms, swing: this.swinging.uniforms };
    this.renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true });
    this.renderer.outputColorSpace = LinearSRGBColorSpace;
    this.camera = new OrthographicCamera();
    this.raycaster = new Raycaster();
    this.side = new HemisphereLight(0xffffff, 0xffffff, Math.PI);
    this.side.color.setScalar(SIDE_LIGHT.bright);
    this.side.groundColor.setScalar(SIDE_LIGHT.dark);
    this.solid = lit(this.look);
    this.glass = glassy(this.look);
    this.front = overlay(this.look);
    this.mask = masked(this.look);
    this.paper = layered(new MeshBasicMaterial(), { ...PLAIN, swing: this.swinging.uniforms });
    this.ink = new ShaderMaterial({ vertexShader: INK_VERTEX, fragmentShader: INK_FRAGMENT, side: DoubleSide, uniforms: { crop: UNCUT, ink: { value: [0, 0, 0] }, pixel: { value: new Vector2() }, ...this.swinging.uniforms } });
    this.wire = new ShaderMaterial({ vertexShader: WIRE_VERTEX, fragmentShader: WIRE_FRAGMENT, wireframe: true, transparent: true, depthTest: false, depthWrite: false, uniforms: { crop: UNCUT, ink: this.ink.uniforms.ink, ...this.swinging.uniforms } });
    this.behind = { value: null };
    this.canvasSize = { value: new Vector2() };
    this.pixels = { value: 1 };
    this.ripples = this.ripple(UNCUT);
    this.house = this.group();
    this.picks = this.group();
    this.shell = new Group();
    this.walls = [];
    this.frames = [];
    this.mirrors = [];
    this.storey = -1;
    this.scene = new Scene().add(this.side, new DirectionalLight(0xffffff, TOP_LIGHT * Math.PI), this.house);
  }

  group() {
    const group = new Group();
    group.matrixAutoUpdate = false;
    group.matrix.copy(PLAN);
    return group;
  }

  ripple(crop, look = this.look) {
    const material = new ShaderMaterial({ vertexShader: RIPPLE_VERTEX, fragmentShader: RIPPLE_FRAGMENT, vertexColors: true, transparent: true, blending: NoBlending, uniforms: { crop, behind: this.behind, size: this.canvasSize, scale: this.pixels, dressing: look.dressing, sky: look.light.sky, noise: NOISE_MAP, ...look.swing } });
    return Object.assign(material, {
      onBeforeCompile(shader) {
        if (look.textured) shader.fragmentShader = `#define RIPPLED\n${shader.fragmentShader}`;
      },
      customProgramCacheKey: () => `ripple ${look.textured}`,
    });
  }

  async prepare() {
    const look = { ...this.look, textured: true };
    const { opaque, rippled } = new Sketch();
    this.prepared = [
      new Mesh(opaque.geometry(), lit(look)),
      new Mesh(rippled.geometry(), this.ripple(UNCUT, look)),
      new Mesh(opaque.geometry(), lit(look, UNCUT, { plane: { value: [] }, low: { value: [] } })),
    ];
    const { renderer, camera, scene } = this;
    if (renderer.extensions.has("KHR_parallel_shader_compile")) await Promise.all(this.prepared.map((mesh) => renderer.compileAsync(mesh, camera, scene)));
    else {
      this.stalling = true;
      await new Promise((resolve) => (window.requestIdleCallback ? requestIdleCallback(resolve, { timeout: IDLE_MS }) : setTimeout(resolve)));
      for (const mesh of this.prepared) renderer.compile(mesh, camera, scene);
      await compiled(renderer.getContext());
      for (const mesh of this.prepared) renderer.properties.get(mesh.material).currentProgram.getUniforms();
    }
    this.look.textured = true;
    this.stalling = false;
    const materials = [this.solid, this.glass, this.front, this.mask, this.ripples, ...this.walls.flatMap((wall) => Object.values(wall.materials)), ...this.veils.flatMap(({ faded }) => faded)];
    for (const material of materials) material.needsUpdate = true;
    this.redraw();
  }

  dress(share) {
    if (!this.look.textured) return false;
    const { dressing } = this.look;
    dressing.value = Math.min(1, dressing.value + share);
    return dressing.value < 1;
  }

  mirror({ corners, normal, bias, storey }) {
    const geometry = new BufferGeometry().setAttribute("position", new Float32BufferAttribute([0, 1, 2, 0, 2, 3].flatMap((k) => corners[k]), 3));
    const target = new WebGLRenderTarget(MIRROR_STEP, MIRROR_STEP, { samples: 4 });
    const material = new ShaderMaterial({ vertexShader: MIRROR_VERTEX, fragmentShader: MIRROR_FRAGMENT, side: DoubleSide, uniforms: { bias: { value: bias }, crop: UNCUT, seen: { value: target.texture }, frame: { value: new Vector4() } } });
    return { corners, normal, storey, low: Math.min(...corners.map(([, , z]) => z)), target, material, mesh: drawn(geometry, material, 0) };
  }

  reflect({ corners, normal, target, material, mesh }, paper) {
    const { renderer, camera, house, side } = this;
    const { width, height } = renderer.domElement;
    const spots = corners.map((corner) => this.project(corner).map((v) => v * this.ratio));
    const [left, top] = [0, 1].map((k) => Math.max(0, Math.floor(Math.min(...spots.map((spot) => spot[k])))));
    const [right, bottom] = [width, height].map((most, k) => Math.min(most, Math.ceil(Math.max(...spots.map((spot) => spot[k])))));
    mesh.visible = normal[0] * this.ray[0] + normal[1] * this.ray[1] > 0.02 && Math.min(right - left, bottom - top) >= SMALLEST_MIRROR;
    if (!mesh.visible) return;
    const [w, h] = [right - left, bottom - top].map((size) => Math.ceil(size / MIRROR_STEP) * MIRROR_STEP);
    if (target.width !== w || target.height !== h) target.setSize(w, h);
    material.uniforms.frame.value.set(left, height - top - h, w, h);

    const facing = world(normal);
    const plane = new Plane().setFromNormalAndCoplanarPoint(facing, world(corners[0]));
    const [x, y, z] = facing.toArray();
    const flip = new Matrix4().set(
      1 - 2 * x * x, -2 * x * y, -2 * x * z, -2 * x * plane.constant,
      -2 * x * y, 1 - 2 * y * y, -2 * y * z, -2 * y * plane.constant,
      -2 * x * z, -2 * y * z, 1 - 2 * z * z, -2 * z * plane.constant,
      0, 0, 0, 1,
    );
    camera.setViewOffset(width, height, left, top, w, h);
    const beyond = plane.clone().negate().applyMatrix4(camera.matrixWorldInverse);
    const clip = new Vector4(...beyond.normal.toArray(), beyond.constant);
    const far = new Vector4(Math.sign(clip.x), Math.sign(clip.y), 1, 1).applyMatrix4(camera.projectionMatrixInverse);
    clip.multiplyScalar(2 / clip.dot(far));
    const { elements } = camera.projectionMatrix;
    [elements[2], elements[6], elements[10], elements[14]] = [clip.x, clip.y, clip.z, clip.w - 1];

    const hidden = [mesh, ...this.wavies].filter(({ visible }) => visible);
    for (const other of hidden) other.visible = false;
    const light = side.position.clone();
    side.position.reflect(facing);
    house.matrix.premultiply(flip);
    house.matrixWorldNeedsUpdate = true;
    renderer.setClearColor(new Color(...rgb(paper)), 1);
    renderer.setRenderTarget(target);
    renderer.render(this.scene, camera);
    renderer.setRenderTarget(null);
    renderer.setClearColor(0, 0);
    house.matrix.copy(PLAN);
    house.matrixWorldNeedsUpdate = true;
    side.position.copy(light);
    for (const other of hidden) other.visible = true;
    camera.clearViewOffset();
  }

  rippled(sketch, material) {
    const mesh = drawn(sketch.rippled.geometry(), material, 1);
    const gl = this.renderer.getContext();
    mesh.onBeforeRender = () => {
      if (mesh.material.uniforms?.behind !== this.behind) return;
      if (this.sighted && !this.copied) {
        this.copied = true;
        const frame = this.glazed();
        if (frame) this.snapshot(frame);
      }
      if (!this.asking) return;
      mesh.userData.query ??= gl.createQuery();
      gl.beginQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE, mesh.userData.query);
      this.asking.push(mesh.userData.query);
      this.counting = mesh;
    };
    mesh.onAfterRender = () => {
      if (this.counting !== mesh) return;
      gl.endQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE);
      this.counting = undefined;
    };
    return mesh;
  }

  watch() {
    if (this.watching) return;
    this.watching = true;
    requestAnimationFrame(() => {
      this.watching = false;
      const gl = this.renderer.getContext();
      if (gl.isContextLost()) this.asked = undefined;
      if (!this.asked) return;
      const { queries, fence, outdated } = this.asked;
      if (fence && gl.clientWaitSync(fence, 0, 0) === gl.TIMEOUT_EXPIRED) return this.watch();
      gl.deleteSync(fence);
      this.asked.fence = null;
      if (!queries.every((query) => gl.getQueryParameter(query, gl.QUERY_RESULT_AVAILABLE))) return this.watch();
      const sighted = !queries.length || queries.some((query) => gl.getQueryParameter(query, gl.QUERY_RESULT));
      this.asked = undefined;
      if (sighted === this.sighted && !outdated) return;
      this.sighted = sighted;
      this.redraw();
    });
  }

  glazed() {
    const { x: width, y: height } = this.canvasSize.value;
    const margin = Math.ceil(GLASS_REACH * this.pixels.value) + 2;
    const frame = [Infinity, Infinity, -Infinity, -Infinity];
    for (const mesh of this.wavies) {
      if (!mesh.visible || mesh.material.uniforms?.behind !== this.behind) continue;
      const { min, max } = reachOf(mesh);
      if (min.x > max.x) continue;
      const low = Math.min(min.z, mesh.material.uniforms.crop.value);
      const spread = this.swinging.doors.some(({ id }) => this.swinging.ajar(id)) ? DOOR_REACH : 0;
      for (let corner = 0; corner < 8; corner++) {
        const { x, y } = CORNER.set(corner & 1 ? max.x + spread : min.x - spread, corner & 2 ? max.y + spread : min.y - spread, corner & 4 ? max.z : low).applyMatrix4(mesh.matrixWorld).project(this.camera);
        frame[0] = Math.min(frame[0], x);
        frame[1] = Math.min(frame[1], y);
        frame[2] = Math.max(frame[2], x);
        frame[3] = Math.max(frame[3], y);
      }
    }
    const [left, bottom, right, top] = frame.map((edge, i) => {
      const most = i % 2 ? height : width;
      const pixel = ((edge + 1) / 2) * most;
      return Math.max(0, Math.min(most, i < 2 ? Math.floor(pixel) - margin : Math.ceil(pixel) + margin));
    });
    return right > left && top > bottom ? [left, bottom, right, top] : undefined;
  }

  snapshot(frame) {
    const { renderer } = this;
    const gl = renderer.getContext();
    if (!this.album) {
      renderer.initTexture(this.behind.value);
      this.album = gl.createFramebuffer();
      renderer.state.bindFramebuffer(gl.DRAW_FRAMEBUFFER, this.album);
      gl.framebufferTexture2D(gl.DRAW_FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, renderer.properties.get(this.behind.value).__webglTexture, 0);
    }
    renderer.state.bindFramebuffer(gl.DRAW_FRAMEBUFFER, this.album);
    gl.blitFramebuffer(...frame, ...frame, gl.COLOR_BUFFER_BIT, gl.NEAREST);
    renderer.state.bindFramebuffer(gl.DRAW_FRAMEBUFFER, null);
  }

  veil({ sketch, storey, reveal, seeThrough, door }) {
    const faded = [glassy(this.look), glassy(this.look)];
    const [body, clear, lines] = [drawn(sketch.opaque.geometry(), this.solid, 4), drawn(sketch.clear.geometry(), faded[1], 4), this.strokes(sketch)];
    const mask = drawn(body.geometry, this.mask, 3);
    return { storey, reveal, seeThrough, door, shown: 1, faded, body, clear, mask, whole: this.solid, meshes: [body, clear, lines, mask] };
  }

  strokes(sketch) {
    const mesh = drawn(new BufferGeometry(), this.ink, 3);
    this.unwritten.push([mesh, sketch]);
    return mesh;
  }

  load({ sketch, starts, frames, walls, veils, radius, tall, box, lamps, doors, pits, solids, shape, partial }) {
    this.look.solids.value.dispose();
    this.look.solids.value = mapOf(solids);
    this.swinging.load(doors);
    this.sightings.clear();
    this.unwritten = [];
    for (const { userData } of this.wavies ?? []) this.renderer.getContext().deleteQuery(userData.query ?? null);
    this.renderer.getContext().deleteSync(this.asked?.fence ?? null);
    this.asked = undefined;
    this.sighted = true;
    for (const { geometry } of [this.opaque, this.clear, this.wavy, this.lines, ...this.shell.children, ...this.frames.flat(), ...(this.veils ?? []).flatMap(({ meshes }) => meshes), ...this.picks.children].filter(Boolean)) geometry.dispose();
    const { properties } = this.renderer;
    for (const material of [...this.walls.flatMap(({ materials }) => Object.values(materials)), ...(this.veils ?? []).flatMap(({ faded }) => faded), ...this.mirrors.map(({ material }) => material)]) {
      if (properties.get(material).currentProgram?.usedTimes !== 1) material.dispose();
    }
    for (const { mesh, target } of this.mirrors) [mesh.geometry, target].forEach((made) => made.dispose());
    this.mirrors = sketch.mirrors.map((mirror) => this.mirror(mirror));
    this.reach = (radius + tall) * 3;
    this.centres = sketch.clear.centres;
    this.order = undefined;
    this.starts = starts;
    this.opaque = drawn(sketch.opaque.geometry(), this.solid, 0);
    this.clear = drawn(sketch.clear.geometry(), this.glass, 2);
    this.clear.geometry.setIndex(Array.from({ length: sketch.clear.count }, (_, i) => i));
    this.lines = this.strokes(sketch);
    this.wavy = this.rippled(sketch, this.ripples);
    this.frames = frames.map((frame) => [drawn(frame.opaque.geometry(), this.solid, 0), this.rippled(frame, this.ripples), drawn(frame.front.geometry(), this.front, 1.5)]);
    this.veils = veils.map((veil) => this.veil(veil));
    this.walls = walls.map((wall) => {
      const level = wall.base + wall.tall;
      const crop = { value: level };
      const slopes = Array.from({ length: MOST_RAMPS }, (_, i) => wall.ramps?.[i] ?? { plane: [0, 0, 1e6] });
      const ramps = wall.ramps?.length ? { plane: { value: slopes.map(({ plane }) => new Vector3(...plane)) }, low: { value: slopes.map(() => crop.value) } } : undefined;
      const materials = { whole: lit(this.look, crop, ramps), rippled: this.ripple(crop), front: overlay(this.look, crop), clear: glassy(this.look, crop, ramps), faded: glassy(this.look, crop, ramps), mask: masked(this.look, crop, ramps) };
      const parts = [
        [drawn(wall.sketch.opaque.geometry(), materials.whole, wall.reveal ? 4 : 0), "whole"],
        [this.rippled(wall.sketch, materials.rippled), "rippled"],
        [drawn(wall.sketch.front.geometry(), materials.front, 1.5), "front"],
        [drawn(wall.sketch.clear.geometry(), materials.clear, 2), "clear"],
      ].filter(([{ geometry }]) => geometry.attributes.position.count);
      const body = parts[0][0];
      const mask = wall.reveal && drawn(body.geometry, materials.mask, 3);
      return { ...wall, level, crop, low: ramps?.low, materials, parts, meshes: [...parts.map(([mesh]) => mesh), ...(mask ? [mask] : [])], shown: 1, faded: [materials.faded, materials.clear], body, mask, whole: materials.whole };
    });
    this.wavies = [this.wavy, ...this.frames.map(([, rippled]) => rippled), ...this.walls.flatMap(({ parts }) => parts.filter(([, part]) => part === "rippled").map(([mesh]) => mesh))];
    this.partial = partial;
    this.lighting.load({
      lamps, box, tall, shape,
      casters: [
        ...starts.map((from, storey) => ({ geometry: this.opaque.geometry, storey, from, to: starts[storey + 1] })),
        ...this.walls.map(({ body: { geometry }, storey }) => ({ geometry, storey })),
        ...this.veils.filter(({ seeThrough }) => !seeThrough).map(({ body: { geometry }, storey }) => ({ geometry, storey })),
      ],
    });
    this.settled = false;
    this.begun = false;
    this.shell.clear().add(...this.walls.flatMap(({ meshes }) => meshes));
    this.lid.geometry.dispose();
    this.lid.geometry = lidOver(pits);
    this.house.clear().add(this.lid, this.opaque, this.clear, this.wavy, this.lines, ...this.frames.flat(), this.shell, ...this.mirrors.map(({ mesh }) => mesh), ...this.veils.flatMap(({ meshes }) => meshes));
    this.picks.clear().add(...sketch.picks.map(({ geometry, lift = 0, ...pick }) => {
      const mesh = Object.assign(new Mesh(geometry), { userData: pick });
      mesh.position.z = lift;
      return mesh;
    }));
    this.picks.updateMatrixWorld(true);
  }

  aim({ right, down, ray }, target, scale, [width, height], inset) {
    const { camera, side } = this;
    this.size = [width, height];
    this.inset = inset;
    this.ray = ray;
    this.look.gaze.value.set(...ray);
    const [x, y, z] = [world(right), world(down).negate(), world(ray)];
    camera.quaternion.setFromRotationMatrix(new Matrix4().makeBasis(x, y, z));
    camera.position.copy(world(target)).addScaledVector(z, this.reach);
    const [w, h, shift] = [width, height, inset].map((size) => size / 2 / scale);
    Object.assign(camera, { left: shift - w, right: shift + w, top: h, bottom: -h, near: 0, far: 2 * this.reach });
    camera.updateProjectionMatrix();
    camera.updateMatrixWorld();
    side.position.copy(x);
  }

  cropped({ storey, outward, beside = [], room }) {
    return this.lower && storey === this.storey && outward && [outward, ...beside].every(([x, y]) => {
      const facing = x * this.ray[0] + y * this.ray[1];
      return facing > 0 && room * facing > HIDDEN_DEPTH * this.ray[2];
    });
  }

  faces({ facing: [x, y] }) {
    return x * this.ray[0] + y * this.ray[1] > REVEAL * Math.hypot(this.ray[0], this.ray[1]);
  }

  unveil(flat, share) {
    let moving = false;
    for (const veil of [...this.veils, ...this.walls.filter(({ reveal }) => reveal)]) {
      const goal = !flat && veil.storey === this.storey && !this.swinging.ajar(veil.door) && this.faces(veil.reveal) ? veil.reveal.opacity : 1;
      veil.shown += Math.max(-share, Math.min(share, goal - veil.shown));
      moving ||= veil.shown !== goal;
      const see = !flat && veil.shown < 1;
      veil.body.renderOrder = see ? 4 : 0;
      veil.mask.visible = see && veil.shown > 0 && veil.body.visible;
      if (flat) continue;
      for (const material of veil.faded) material.opacity = veil.shown;
      if (veil.clear) veil.clear.material = veil.faded[1];
      veil.body.material = see ? veil.faded[0] : veil.whole;
      veil.body.visible &&= veil.shown > 0;
    }
    return moving;
  }

  cutaway(share) {
    let moving = false;
    for (const wall of this.walls) {
      const goal = wall.base + (this.cropped(wall) ? wall.room * CROP : wall.tall);
      const step = share === undefined ? wall.tall : wall.tall * (1 - CROP) * share;
      wall.level += Math.max(-step, Math.min(step, goal - wall.level));
      wall.crop.value = Math.min(wall.level, UNCUT.value);
      moving ||= wall.level !== goal;
    }
    for (const { low, ramps } of this.walls) if (low) ramps.forEach(({ outer }, i) => { low.value[i] = this.walls.find(({ sketch }) => sketch === outer).crop.value; });
    return moving;
  }

  stand({ cut, storey, lower }) {
    UNCUT.value = cut;
    Object.assign(this, { storey, lower });
  }

  sort(shown, still) {
    const depth = ({ centre, limb }) => (still ? 0 : this.swinging.moved(limb, centre).reduce((sum, v, i) => sum + v * this.ray[i], 0));
    const order = this.centres.filter(shown).map((face) => [depth(face), face]).sort(([a], [b]) => a - b).map(([, face]) => face);
    if (order.length === this.order?.length && order.every((face, i) => face === this.order[i])) return;
    this.order = order;
    const { index } = this.clear.geometry;
    let at = 0;
    for (const { first, count } of order) for (let i = 0; i < count; i++) index.array[at++] = first + i;
    index.needsUpdate = true;
    this.clear.geometry.setDrawRange(0, at);
  }

  draw({ style, paper, ink, light }) {
    const { renderer } = this;
    if (renderer.getContext().isContextLost()) return false;
    const lineArt = style === "line-art";
    const solid = style === "solid";
    const wire = style === "wireframe";
    const flat = lineArt ? this.paper : wire ? this.wire : undefined;
    const [width, height] = this.size;
    const now = performance.now();
    const pose = [...this.camera.matrixWorld.elements, this.camera.left, this.camera.right, this.camera.top].join();
    if (this.pose && pose !== this.pose) this.turned = now;
    this.pose = pose;
    const moving = SHARP_MS - (now - this.turned);
    clearTimeout(this.sharpening);
    if (moving > 0) this.sharpening = setTimeout(this.redraw, moving);
    this.ratio = moving > 0 ? Math.min(devicePixelRatio, Math.sqrt(MOVING_PIXELS / (width * height))) : devicePixelRatio;
    const [pw, ph] = [Math.round(width * this.ratio), Math.round(height * this.ratio)];
    if (renderer.domElement.width !== pw || renderer.domElement.height !== ph) renderer.setSize(pw, ph, false);
    this.opaque.material = flat ?? this.solid;
    this.clear.material = flat ?? this.glass;
    this.wavy.material = flat ?? this.ripples;
    this.lines.visible = lineArt;
    this.lid.visible = !wire;
    if (lineArt) for (const [mesh, sketch] of this.unwritten.splice(0)) mesh.geometry = sketch.edgeGeometry();
    const lowest = Math.max(0, this.storey);
    const highest = this.storey < 0 ? Infinity : this.storey;
    const within = (storey) => storey >= lowest && (storey <= highest || storey === this.frames.length - 1);
    this.frames.forEach((frame, storey) => frame.forEach((mesh, i) => Object.assign(mesh, { visible: !solid && within(storey), material: flat ?? [this.solid, this.ripples, this.front][i] })));
    for (const { storey, materials, parts } of this.walls) {
      const visible = solid ? storey <= highest || within(storey) : storey < lowest && !wire;
      for (const [mesh, part] of parts) Object.assign(mesh, { visible, material: flat ?? materials[part] });
    }
    for (const { storey, seeThrough, meshes: [body, clear, lines] } of this.veils) {
      body.visible = clear.visible = seeThrough ? !solid && within(storey) : !wire || storey >= lowest;
      body.material = clear.material = flat;
      lines.visible = lineArt;
    }
    this.solidWalls = solid;
    this.opaque.geometry.setDrawRange(wire ? this.starts[lowest] : 0, Infinity);
    const passed = Math.min(now - this.stepped, 32);
    const share = passed / CROP_MS;
    this.stepped = now;
    const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const dressing = this.dress(flat || still ? 1 : passed / DRESS_MS);
    const swinging = this.swinging.step(still || !this.begun ? Infinity : passed);
    if (swinging.length) this.lighting.disturb(swinging);
    const lighting = this.lighting.update(renderer, flat ? undefined : light, { whole: this.look.textured && !this.partial, step: flat || still || !this.begun ? 1 : passed / LIGHT_MS, cut: UNCUT.value });
    const fading = this.unveil(Boolean(flat), this.begun && !still ? share : 1);
    const cutting = this.cutaway(solid && this.settled && !still ? share : undefined);
    this.begun = true;
    this.settled = solid;
    this.paper.color.setRGB(...rgb(paper));
    this.ink.uniforms.ink.value = rgb(ink);
    this.ink.uniforms.pixel.value.set(LINE_WIDTH / width, LINE_WIDTH / height);
    this.sort(({ storey, frame, cap }) => (frame ? !solid && within(storey) && (!cap || storey === this.storey) : !wire || storey >= lowest), wire);
    if (this.canvasSize.value.x !== pw || this.canvasSize.value.y !== ph) {
      this.behind.value?.dispose();
      this.behind.value = new FramebufferTexture(pw, ph);
      renderer.getContext().deleteFramebuffer(this.album ?? null);
      this.album = undefined;
      this.canvasSize.value.set(pw, ph);
    }
    this.pixels.value = pw / (this.camera.right - this.camera.left);
    for (const mirror of this.mirrors) {
      if (flat || mirror.storey !== this.storey || mirror.low >= UNCUT.value) mirror.mesh.visible = false;
      else this.reflect(mirror, paper);
    }
    for (const material of [this.ripples, ...this.walls.map(({ materials }) => materials.rippled)]) material.colorWrite = material.depthWrite = this.sighted;
    this.copied = false;
    this.asking = this.asked || !this.look.textured ? undefined : [];
    if (this.asked) this.asked.outdated = true;
    this.shade(flat);
    if (this.asking) {
      const gl = renderer.getContext();
      this.asked = { queries: this.asking, fence: gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0) };
      this.asking = undefined;
      this.watch();
    }
    this.preparing ??= this.prepare();
    return fading || cutting || dressing || lighting || swinging.length;
  }

  shade(flat) {
    const { renderer, scene, camera } = this;
    if (flat) return renderer.render(scene, camera);
    const [bodies, later] = [new Set(), []];
    this.house.traverse((mesh) => {
      const { material, visible } = mesh;
      if (!material || !visible || mesh === this.lid) return;
      if (material.isMeshLambertMaterial && !material.transparent) bodies.add(material);
      else later.push(mesh);
    });
    for (const mesh of later) mesh.visible = false;
    for (const material of bodies) material.colorWrite = false;
    renderer.render(scene, camera);
    for (const mesh of later) mesh.visible = true;
    for (const material of bodies) material.colorWrite = true;
    renderer.autoClear = false;
    renderer.render(scene, camera);
    renderer.autoClear = true;
  }

  project(at) {
    const { x, y } = world(at).project(this.camera);
    return [((x + 1) / 2) * this.size[0], ((1 - y) / 2) * this.size[1]];
  }

  under([x, y]) {
    this.raycaster.setFromCamera(new Vector2((2 * x - this.inset) / this.size[0], (-2 * y) / this.size[1]), this.camera);
    const own = ({ storey }) => storey === this.storey;
    const faces = ({ outward }) => outward && outward[0] * this.ray[0] + outward[1] * this.ray[1] > 0;
    const open = (pick, height) => this.walls.filter((wall) => wall.owned.includes(pick.ref)).every((wall) => (own(pick) ? !this.solidWalls || height <= wall.crop.value : faces(wall)));
    const near = this.picks.children.filter(({ userData }) => own(userData) || userData.kind === "opening");
    return this.raycaster.intersectObjects(near, false).filter(({ object, point }) => point.y < UNCUT.value && open(object.userData, point.y)).map(({ object }) => object.userData);
  }

  doorAt([x, y], touch) {
    const { swinging, camera, size: [width, height], storey } = this;
    const spotOf = (at) => {
      const seen = world(at).project(camera);
      return [(seen.x * width + this.inset) / 2, (-seen.y * height) / 2];
    };
    const reach = Math.max(HANDLE_PIXELS[touch ? "touch" : "mouse"], (HANDLE_REACH * this.pixels.value) / this.ratio);
    const near = swinging.doors.flatMap((door, i) => {
      if (storey >= 0 && door.storey > storey) return [];
      const moved = (at) => swinging.moved(i + 1, at);
      const grip = !swinging.behind(i, this.ray) && door.handle;
      const middle = moved(grip || [0, 1, 2].map((k) => (door.area[0][k] + door.area[2][k]) / 2));
      const spot = spotOf(middle);
      const within = !grip && inside(door.area.map((at) => spotOf(moved(at))).map(([x, y]) => ({ x, y })), x, y);
      const away = grip ? Math.hypot(spot[0] - x, spot[1] - y) : within ? 0 : Infinity;
      if (away >= reach || middle[2] >= UNCUT.value) return [];
      const spots = grip ? [-HANDLE_SIZE, HANDLE_SIZE].flatMap((x) => [-HANDLE_SIZE, HANDLE_SIZE].flatMap((y) => [-HANDLE_SIZE, HANDLE_SIZE].map((z) => [middle[0] + x, middle[1] + y, middle[2] + z]))) : door.area.map(moved);
      return [{ id: door.id, mark: i + (door.handle && !grip ? 0.5 : 1), strength: grip ? 1 : 0.45, spots, away }];
    });
    return near.sort((a, b) => a.away - b.away).find(({ id, mark, strength, spots }) => {
      const { left, top, wide, high, shows } = this.sighting(id, mark, spots);
      if (strength === 1) return shows.filter(Boolean).length > ENOUGH;
      const [column, row] = [((x + (width - this.inset) / 2 - left) / wide) * PROBE, ((top + high - (y + height / 2)) / high) * PROBE].map(Math.floor);
      return shows[row * PROBE + column];
    });
  }

  sighting(id, mark, spots) {
    const { renderer, camera, scene, wavies, size: [width, height], swinging: { uniforms: { hovered } }, ink: { uniforms: { pixel } } } = this;
    if (this.sightings.has(id)) return this.sightings.get(id);
    this.probe ??= new WebGLRenderTarget(PROBE, PROBE);
    const seen = spots.map((at) => world(at).project(camera));
    const [left, right] = [Math.min, Math.max].map((most) => ((most(...seen.map(({ x }) => x)) + 1) / 2) * width);
    const [top, bottom] = [Math.max, Math.min].map((most) => ((1 - most(...seen.map(({ y }) => y))) / 2) * height);
    const [was, lines, shown] = [hovered.value, pixel.value.clone(), wavies.filter(({ visible }) => visible)];
    camera.setViewOffset(width, height, left, top, right - left, bottom - top);
    pixel.value.setScalar((2 * LINE_WIDTH) / PROBE);
    for (const mesh of shown) mesh.visible = false;
    renderer.setRenderTarget(this.probe);
    const [without, green] = [[-1, 0], [mark, 1]].map((value) => {
      hovered.value = value;
      renderer.render(scene, camera);
      const pixels = new Uint8Array(PROBE * PROBE * 4);
      renderer.readRenderTargetPixels(this.probe, 0, 0, PROBE, PROBE, pixels);
      return pixels;
    });
    renderer.setRenderTarget(null);
    for (const mesh of shown) mesh.visible = true;
    camera.clearViewOffset();
    pixel.value.copy(lines);
    hovered.value = was;
    const shows = Array.from({ length: PROBE * PROBE }, (_, i) => [0, 1, 2].some((k) => Math.abs(without[4 * i + k] - green[4 * i + k]) > CHANGED));
    const sighting = { left, top, wide: right - left, high: bottom - top, shows };
    this.sightings.set(id, sighting);
    return sighting;
  }

  ground(level) {
    const spot = this.raycaster.ray.intersectPlane(new Plane(new Vector3(0, 1, 0), -level), new Vector3());
    return spot && [spot.x, spot.z];
  }
}
