import {
  BufferGeometry, Camera, DepthTexture, DoubleSide, FloatType, LessEqualCompare, LinearFilter, Matrix4, Mesh, RedFormat, Scene, ShaderMaterial, Vector2, Vector3, Vector4, WebGLRenderTarget,
} from "three";
import { LAMP_LIMIT } from "./house.js";
import { BRIGHT, DETAILS, DIGIT, GLOW, SHADOWLESS } from "./sketch.js";
import { LIMB } from "./swing.js";
import { towardsSun } from "./sun.js";

const FADE_MS = 350;
const SUN_SIZE = 2048;
const SUN_STEP = Math.cos(Math.PI / 720);
const SUN_MARGIN = 45;
const TILE = matchMedia("(pointer: coarse)").matches ? 192 : 320;
const COLUMNS = 12;
const ROWS = (LAMP_LIMIT * 6) / COLUMNS;
const NEAR = 2;
const LAMPS_PER_FRAME = 2;
const EVENLY = [1, 1, 1];
const SKY = [
  [-12, [0.27, 0.32, 0.46]],
  [-5, [0.44, 0.44, 0.58]],
  [0, [0.66, 0.6, 0.62]],
  [8, [0.74, 0.75, 0.79]],
  [25, [0.78, 0.81, 0.86]],
];
const SUN = [
  [-0.8, [0, 0, 0]],
  [2, [0.42, 0.2, 0.08]],
  [10, [0.62, 0.45, 0.27]],
  [30, [0.66, 0.6, 0.48]],
];
const OVERCAST = [0.92, 0.94, 0.97];
const DAYLIGHT = [-4, 10];

const mixed = (a, b, share) => a.map((v, i) => v + (b[i] - v) * share);
const share = (value, [from, to]) => Math.max(0, Math.min(1, (value - from) / (to - from)));
const along = (stops, value) => {
  const next = stops.findIndex(([at]) => at > value);
  if (next < 1) return stops.at(next)[1];
  const [[from, a], [to, b]] = [stops[next - 1], stops[next]];
  return mixed(a, b, (value - from) / (to - from));
};

export const LIGHT_VERTEX = {
  declare: "varying vec3 facing; varying float lid; varying vec3 place;",
  write: "facing = spun(normal);\nlid = crop;",
};

const TINT = "uniform vec3 sky; varying vec3 facing; varying float lid; varying vec3 place;";
const DOOR_WIDTH = 90;
const SHADOWS = `
uniform highp sampler2DShadow sunMap; uniform highp sampler2D lampMap;
uniform mat4 sunView; uniform vec3 sunWay; uniform vec3 sunTone;
uniform int lampCount; uniform vec4 lampSpot[${LAMP_LIMIT}]; uniform vec4 lampTone[${LAMP_LIMIT}]; uniform vec2 lampSpan[${LAMP_LIMIT}]; uniform vec2 lampRow[${LAMP_LIMIT}]; uniform float glow[${LAMP_LIMIT}];
float sunny(vec3 spot, vec3 face) {
  float slope = dot(face, sunWay);
  if (slope <= 0.0 || sunTone.r <= 0.0) return 0.0;
  vec3 at = (sunView * vec4(spot + face * 1.6, 1.0)).xyz * 0.5 + 0.5;
  at.z -= 0.0006;
  const float reach = 1.3 / ${SUN_SIZE}.0;
  float seen = textureLod(sunMap, at, 0.0);
  seen += textureLod(sunMap, at + vec3(reach, 0.4 * reach, 0.0), 0.0);
  seen += textureLod(sunMap, at + vec3(-reach, -0.4 * reach, 0.0), 0.0);
  seen += textureLod(sunMap, at + vec3(-0.4 * reach, reach, 0.0), 0.0);
  seen += textureLod(sunMap, at + vec3(0.4 * reach, -reach, 0.0), 0.0);
  return slope * seen / 5.0;
}
float reached(vec3 ray, float far, float lamp) {
  vec3 size = abs(ray);
  bool first = size.x > size.y && size.x > size.z;
  bool second = size.y > size.z;
  vec3 turned = first ? ray : second ? ray.yzx : ray.zxy;
  float along = abs(turned.x);
  vec2 at = turned.yz / along;
  float tile = lamp * 6.0 + (first ? 0.0 : second ? 2.0 : 4.0) + step(0.0, turned.x);
  along = max(along * 0.995 - 0.6, ${NEAR.toFixed(1)});
  float depth = 0.5 + 0.5 * (far + ${NEAR.toFixed(1)} - 2.0 * far * ${NEAR.toFixed(1)} / along) / (far - ${NEAR.toFixed(1)});
  at = (at * 0.5 + 0.5) * ${TILE}.0;
  ivec2 corner = ivec2(mod(tile, ${COLUMNS}.0), floor(tile / ${COLUMNS}.0)) * ${TILE};
  at = clamp(at - 0.5, 0.0, ${TILE - 1.001});
  ivec2 place = corner + ivec2(at);
  vec2 off = fract(at);
  vec4 near = vec4(texelFetch(lampMap, place, 0).r, texelFetch(lampMap, place + ivec2(1, 0), 0).r, texelFetch(lampMap, place + ivec2(0, 1), 0).r, texelFetch(lampMap, place + 1, 0).r);
  vec4 open = step(vec4(depth), near);
  float seen = mix(mix(open.x, open.y, off.x), mix(open.z, open.w, off.x), off.y);
  return seen;
}
vec3 lamplight(vec3 spot, vec3 face) {
  vec3 sum = vec3(0.0);
  for (int i = 0; i < lampCount; i++) {
    if (spot.z < lampSpan[i].x || spot.z > lampSpan[i].y) continue;
    vec4 lamp = lampSpot[i];
    vec3 way = lamp.xyz - spot;
    vec2 row = lampRow[i];
    way.xy += row * clamp(-dot(way.xy, row) / max(dot(row, row), 0.01), -1.0, 1.0);
    float far = dot(way, way) / (lamp.w * lamp.w);
    float slope = dot(face, way);
    if (far > 1.0 || slope <= 0.0) continue;
    slope *= inversesqrt(dot(way, way));
    float fade = (1.0 - far) * (1.0 - far) / (1.0 + dot(way, way) / 25600.0);
    sum += lampTone[i].rgb * slope * fade * reached(spot + face * 2.5 - lamp.xyz, lamp.w, lampTone[i].w);
  }
  return sum / (1.0 + 0.4 * max(sum.r, sum.b));
}
`;
const SHINE = "vec3(1.0, 0.9, 0.66)";

export const lightFragment = (textured) => ({
  declare: textured ? TINT + SHADOWS : TINT,
  write: textured ? `
int light = int(cloth.w + 0.002);
if (light != ${BRIGHT}) outgoingLight *= sky;
if (place.z < lid - 0.05) {
  vec3 face = normalize(facing);
  vec3 added = dressing * diffuseColor.rgb * (sunTone * sunny(place, face) + lamplight(place, face));
  outgoingLight += added * (1.0 - 0.75 * min(outgoingLight, 1.0));
}
if (light == ${DIGIT} && lit()) outgoingLight = mix(outgoingLight, SEGMENT, dressing);
if (light == ${GLOW}) outgoingLight = mix(outgoingLight, ${SHINE}, dressing * glow[int(fract(cloth.w + 0.002) * ${DETAILS}.0)]);
` : "outgoingLight *= sky;\n",
});

const SOFT = { compareFunction: LessEqualCompare, minFilter: LinearFilter, magFilter: LinearFilter };
const target = (width, height, options) => new WebGLRenderTarget(width, height, { format: RedFormat, depthTexture: Object.assign(new DepthTexture(width, height, FloatType), options) });

export class Lighting {
  constructor(swing) {
    this.uniforms = {
      sky: { value: new Vector3(...EVENLY) },
      sunMap: { value: null }, sunView: { value: new Matrix4() }, sunWay: { value: new Vector3(0, 0, 1) }, sunTone: { value: new Vector3() },
      lampMap: { value: null }, lampCount: { value: 0 },
      lampSpot: { value: Array.from({ length: LAMP_LIMIT }, () => new Vector4()) },
      lampTone: { value: Array.from({ length: LAMP_LIMIT }, () => new Vector4()) },
      lampSpan: { value: Array.from({ length: LAMP_LIMIT }, () => new Vector2()) },
      lampRow: { value: Array.from({ length: LAMP_LIMIT }, () => new Vector2()) },
      glow: { value: new Array(LAMP_LIMIT).fill(0) },
    };
    this.cast = new ShaderMaterial({
      side: DoubleSide, colorWrite: false, uniforms: { onto: { value: new Matrix4() }, ...swing },
      vertexShader: `uniform mat4 onto; ${LIMB} void main() { gl_Position = limb == ${SHADOWLESS} ? vec4(2.0, 2.0, 2.0, 1.0) : onto * vec4(moved(position), 1.0); }`,
      fragmentShader: "void main() { gl_FragColor = vec4(1.0); }",
    });
    this.scene = new Scene();
    this.camera = new Camera();
    this.lamps = [];
    this.levels = [];
    this.traced = new Set();
    this.stale = new Set();
  }

  load({ casters, lamps, box, tall, shape }) {
    for (const { geometry } of this.scene.children) geometry.dispose();
    this.scene.clear().add(...casters.map(({ geometry, storey, from = 0, to = Infinity }) => {
      const shape = new BufferGeometry().setAttribute("position", geometry.attributes.position).setAttribute("limb", geometry.attributes.limb);
      shape.setDrawRange(from, to - from);
      return Object.assign(new Mesh(shape, this.cast), { frustumCulled: false, userData: { storey } });
    }));
    if (lamps.length !== this.lamps.length) this.traced.clear();
    Object.assign(this, { lamps, box, tall });
    if (shape === this.shape) return;
    this.shape = shape;
    this.sunDrawn = undefined;
    this.stale = new Set(this.traced);
  }

  disturb(doors) {
    this.sunDrawn = undefined;
    for (const { at: [x, y], storey } of doors) this.lamps.forEach((lamp, i) => {
      const close = Math.hypot(lamp.at[0] - x, lamp.at[1] - y) < lamp.reach + DOOR_WIDTH;
      if (close && this.traced.has(i) && (lamp.outside || lamp.storey === storey || lamp.storey + 1 === storey)) this.stale.add(i);
    });
  }

  approach({ sky, sun, lit }, step) {
    const { uniforms, lamps, levels } = this;
    let moving = false;
    const move = (value, goal) => {
      const next = value + Math.max(-step, Math.min(step, goal - value));
      moving ||= next !== goal;
      return next;
    };
    for (const [vector, goal] of [[uniforms.sky.value, sky], [uniforms.sunTone.value, sun]]) vector.set(...vector.toArray().map((v, i) => move(v, goal[i])));
    lamps.forEach((_, i) => { levels[i] = move(levels[i] ?? 0, lit.has(i) && this.traced.has(i) ? 1 : 0); });
    return moving;
  }

  update(renderer, wanted, { whole, step, cut }) {
    const { uniforms, lamps } = this;
    const { way, daylight = 1, ...goal } = wanted ? this.mood(wanted) : { sky: EVENLY, sun: [0, 0, 0], lit: new Set() };
    let waiting = false;
    if (!whole) Object.assign(goal, { sun: [0, 0, 0], lit: new Set() });
    else {
      if (goal.sun.some(Boolean)) this.shine(renderer, way);
      const fresh = [...[...goal.lit].filter((i) => !this.traced.has(i)), ...[...this.stale].filter((i) => goal.lit.has(i))];
      for (const i of fresh.slice(0, LAMPS_PER_FRAME)) this.trace(renderer, i);
      waiting = fresh.length > LAMPS_PER_FRAME;
    }
    const moving = this.approach(goal, step);
    let count = 0;
    lamps.forEach(({ at, reach, tone, low, high, row = [0, 0] }, i) => {
      const level = this.levels[i];
      uniforms.glow.value[i] = level;
      if (!level || low >= cut) return;
      const strength = level * (1 - 0.65 * daylight);
      uniforms.lampSpot.value[count].set(...at, reach);
      uniforms.lampTone.value[count].set(...tone.map((v) => v * strength), i);
      uniforms.lampRow.value[count].set(...row);
      uniforms.lampSpan.value[count++].set(low, high);
    });
    uniforms.lampCount.value = count;
    return moving || waiting;
  }

  mood({ sun, clouds, front, lit }) {
    const { elevation } = sun;
    const daylight = share(elevation, DAYLIGHT);
    return {
      way: towardsSun(sun, front), daylight, lit,
      sky: mixed(along(SKY, elevation), OVERCAST, daylight * clouds),
      sun: along(SUN, elevation).map((v) => v * (1 - clouds ** 2)),
    };
  }

  shine(renderer, way) {
    if (this.sunDrawn?.dot(new Vector3(...way)) > SUN_STEP) return;
    const { uniforms, box: [x0, x1, y0, y1], tall } = this;
    this.sunMap ??= target(SUN_SIZE, SUN_SIZE, SOFT);
    this.sunDrawn = new Vector3(...way);
    const side = new Vector3(-way[1], way[0], 0).normalize();
    const up = this.sunDrawn.clone().cross(side);
    const corners = [x0 - SUN_MARGIN, x1 + SUN_MARGIN].flatMap((x) => [y0 - SUN_MARGIN, y1 + SUN_MARGIN].flatMap((y) => [-SUN_MARGIN, tall + 2 * SUN_MARGIN].map((z) => new Vector3(x, y, z))));
    const rows = [side, up, this.sunDrawn.clone().negate()].map((axis) => {
      const reach = corners.map((corner) => corner.dot(axis));
      const [low, high] = [Math.min(...reach), Math.max(...reach)];
      return [...axis.toArray().map((v) => (2 * v) / (high - low)), -(high + low) / (high - low)];
    });
    uniforms.sunWay.value.copy(this.sunDrawn);
    uniforms.sunView.value.set(...rows.flat(), 0, 0, 0, 1);
    uniforms.sunMap.value = this.sunMap.depthTexture;
    this.paint(renderer, this.sunMap, [0, 0, SUN_SIZE, SUN_SIZE], uniforms.sunView.value, () => true);
  }

  trace(renderer, i) {
    const { at, reach, storey, outside } = this.lamps[i];
    if (!this.lampMap) {
      this.lampMap = target(COLUMNS * TILE, ROWS * TILE);
      renderer.setRenderTarget(this.lampMap);
      renderer.clear();
    }
    this.uniforms.lampMap.value = this.lampMap.depthTexture;
    this.traced.add(i);
    this.stale.delete(i);
    const [scale, shift] = [(reach + NEAR) / (reach - NEAR), (-2 * reach * NEAR) / (reach - NEAR)];
    for (let face = 0; face < 6; face++) {
      const axis = face >> 1;
      const sign = face % 2 ? 1 : -1;
      const row = (k, factor, extra = 0) => [...[0, 1, 2].map((v) => (v === k ? factor : 0)), extra - at[k] * factor];
      const onto = new Matrix4().set(...row((axis + 1) % 3, 1), ...row((axis + 2) % 3, 1), ...row(axis, sign * scale, shift), ...row(axis, sign));
      const tile = i * 6 + face;
      this.paint(renderer, this.lampMap, [(tile % COLUMNS) * TILE, Math.floor(tile / COLUMNS) * TILE, TILE, TILE], onto, (other) => outside || other === storey || other === storey + 1);
    }
  }

  paint(renderer, target, frame, onto, wanted) {
    for (const mesh of this.scene.children) mesh.visible = wanted(mesh.userData.storey);
    this.cast.uniforms.onto.value = onto;
    target.viewport.set(...frame);
    target.scissor.set(...frame);
    target.scissorTest = true;
    renderer.setRenderTarget(target);
    renderer.render(this.scene, this.camera);
    renderer.setRenderTarget(null);
  }
}
