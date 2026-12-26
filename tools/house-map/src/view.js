import {
  ColorManagement, DirectionalLight, DoubleSide, FramebufferTexture, Group, HemisphereLight, LinearSRGBColorSpace, Matrix4, Mesh, MeshBasicMaterial, MeshLambertMaterial, NoBlending,
  OrthographicCamera, Plane, Raycaster, Scene, ShaderMaterial, Vector2, Vector3, WebGLRenderer,
} from "three";
import { RAMP } from "./house.js";
import { rgb } from "./sketch.js";

ColorManagement.enabled = false;

const FLOOR = new Plane(new Vector3(0, 1, 0), 0);
const PLAN = new Matrix4().makeBasis(new Vector3(1, 0, 0), new Vector3(0, 0, 1), new Vector3(0, 1, 0));
const LINE_WIDTH = 1.3;
const SIDE_LIGHT = { bright: 0.85, dark: 0.63 };
const TOP_LIGHT = 0.26;
const CROP = 0.5;
const CROP_MS = 350;
const HIDDEN_DEPTH = 45;
const MOST_RAMPS = 4;
const REVEAL = Math.cos(Math.PI / 4);
const CORNER = new Vector2();
const GLASS = "vec3(0.663, 0.804, 0.941)";

const INK_VERTEX = `
attribute vec2 corner; attribute vec3 from; attribute vec3 to; attribute vec3 left; attribute vec3 right; attribute float hard; attribute vec4 tone;
uniform vec3 ink; uniform vec2 pixel;
varying vec3 colour;
void main() {
  colour = mix(ink, tone.rgb, tone.a);
  vec4 near = vec4(0.0, 0.0, 1.2, 0.0);
  vec4 a = projectionMatrix * (modelViewMatrix * vec4(from, 1.0) + near);
  vec4 b = projectionMatrix * (modelViewMatrix * vec4(to, 1.0) + near);
  float l = (modelViewMatrix * vec4(left, 0.0)).z;
  float r = (modelViewMatrix * vec4(right, 0.0)).z;
  bool shown = max(l, r) > 0.001 && (hard > 0.5 || min(l, r) <= 0.001);
  vec2 along = (b.xy - a.xy) / pixel;
  float size = length(along);
  vec2 unit = size > 0.001 ? along / size : vec2(1.0, 0.0);
  vec2 shift = (vec2(-unit.y, unit.x) * corner.y + unit * (corner.x * 2.0 - 1.0) * 0.5) * pixel;
  gl_Position = shown ? mix(a, b, corner.x) + vec4(shift, 0.0, 0.0) : vec4(2.0, 2.0, 2.0, 1.0);
}`;
const INK_FRAGMENT = `
varying vec3 colour;
void main() { gl_FragColor = vec4(colour, 1.0); }`;

const NOISE = `
float speck(vec2 at) {
  vec3 mixed = fract(vec3(at.xyx) * 0.1031);
  mixed += dot(mixed, mixed.yzx + 33.33);
  return fract((mixed.x + mixed.y) * mixed.z);
}
float grain(vec2 at) {
  vec2 cell = floor(at);
  vec2 f = fract(at);
  vec2 blend = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
  return mix(mix(speck(cell), speck(cell + vec2(1.0, 0.0)), blend.x), mix(speck(cell + vec2(0.0, 1.0)), speck(cell + vec2(1.0, 1.0)), blend.x), blend.y);
}
`;

const WALLPAPER = `
varying vec4 cloth;
${NOISE}float wallpaper() {
  vec2 at = vec2(cloth.x + cloth.y, cloth.z);
  float near = clamp(1.3 - 1.4 * max(fwidth(at.x), fwidth(at.y)), 0.0, 1.0);
  float stains = grain(at * vec2(0.05, 0.035)) + 0.6 * grain(at * vec2(0.16, 0.11)) - 0.8;
  float threads = grain(at * vec2(1.1, 0.16)) + grain(at * vec2(0.3, 0.9)) - 1.0;
  return 1.0 + cloth.w * (0.1 * stains + 0.13 * near * threads);
}`;

const RIPPLE_VERTEX = `
attribute float bias; attribute float foot;
uniform float crop;
varying vec3 spot; varying vec2 part;
void main() {
  spot = position;
  part = color.xy;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position.xy, min(position.z, crop), 1.0);
  gl_Position.z -= bias;
  if (foot >= crop) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
}`;
const RIPPLE_FRAGMENT = `
uniform sampler2D behind; uniform vec2 size; uniform float scale;
varying vec3 spot; varying vec2 part;
${NOISE}vec2 strokes(vec2 at) {
  vec2 one = mat2(0.83, 0.56, -0.56, 0.83) * at;
  vec2 two = mat2(0.42, -0.91, 0.91, 0.42) * at;
  vec2 curl = 0.6 * vec2(grain(one * 0.08), grain(two * 0.08 + 31.0)) + 0.6 * vec2(grain(two * 0.1 + 7.0), grain(one * 0.1 + 43.0)) + 0.25 * vec2(grain(one * 0.21 + 11.0), grain(two * 0.21 + 53.0));
  vec2 bent = at + 18.0 * curl;
  return vec2(bent.x * 0.95 + 0.35 * bent.y, bent.x * 1.9 - 0.8 * bent.y + 6.0 * grain(at * 0.3 + 71.0));
}
float relief(vec2 at, vec2 kept) {
  vec2 phase = strokes(at);
  return kept.x * sin(phase.x) * (0.35 + 0.65 * grain(at * 0.16 + 3.0)) + kept.y * 0.2 * sin(phase.y) * grain(at * 0.25 + 17.0);
}
void main() {
  vec2 at = vec2(spot.x + spot.y, spot.z);
  vec2 kept = 1.0 - smoothstep(vec2(0.5), vec2(1.7), fwidth(strokes(at)));
  float rise = relief(at, kept);
  vec2 slope = vec2(relief(at + vec2(0.3, 0.0), kept) - rise, relief(at + vec2(0.0, 0.3), kept) - rise) / 0.3;
  slope /= max(1.0, length(slope) / 1.6);
  vec2 shift = slope * 2.2 * scale;
  vec2 rim = (1.0 - abs(part)) / max(fwidth(part), vec2(1e-5));
  shift *= min(1.0, 0.65 * min(rim.x, rim.y) / max(length(shift), 1e-3));
  vec2 here = gl_FragCoord.xy / size;
  vec4 seen = vec4(0.0);
  for (int i = 0; i < 5; i++) seen += texture2D(behind, here + shift / size * (0.6 + 0.2 * float(i)));
  vec4 mixed = mix(seen / 5.0, vec4(${GLASS}, 1.0), 0.3);
  float shine = clamp(0.1 * (slope.x + slope.y), -0.12, 0.18);
  gl_FragColor = vec4(clamp(mixed.rgb + shine * mixed.a, 0.0, 1.0), mixed.a);
}`;

const layered = (material, crop, ramps) => Object.assign(material, {
  onBeforeCompile(shader) {
    shader.vertexShader = shader.vertexShader
      .replace("void main() {", "attribute float bias; attribute float weave; varying vec4 cloth;\nvoid main() {\ncloth = vec4(position, weave);")
      .replace("#include <project_vertex>", "#include <project_vertex>\ngl_Position.z -= bias;");
    if (material.isMeshLambertMaterial) {
      shader.fragmentShader = shader.fragmentShader
        .replace("void main() {", `${WALLPAPER}\nvoid main() {`)
        .replace("#include <color_fragment>", "#include <color_fragment>\ndiffuseColor.rgb *= wallpaper();");
    }
    if (!crop) return;
    shader.uniforms.crop = crop;
    shader.vertexShader = shader.vertexShader
      .replace("void main() {", "attribute float foot; uniform float crop;\nvoid main() {")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\ntransformed.z = min(transformed.z, crop);")
      .replace("gl_Position.z -= bias;", "gl_Position.z -= bias;\nif (foot >= crop) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);");
    if (!ramps) return;
    Object.assign(shader.uniforms, ramps);
    shader.vertexShader = shader.vertexShader
      .replace("uniform float crop;", `uniform float crop; uniform vec3 plane[${MOST_RAMPS}]; uniform float low[${MOST_RAMPS}]; varying float above;`)
      .replace("transformed.z = min(transformed.z, crop);", `
float limit = crop;
for (int i = 0; i < ${MOST_RAMPS}; i++) limit = min(limit, mix(low[i], crop, clamp(dot(plane[i], vec3(position.xy, 1.0)) / ${RAMP.toFixed(1)}, 0.0, 1.0)));
transformed.z = min(transformed.z, limit);
above = limit - foot;`);
    shader.fragmentShader = shader.fragmentShader.replace("void main() {", "varying float above;\nvoid main() {\nif (above <= 0.0) discard;");
  },
  customProgramCacheKey: () => (ramps ? "ramped" : crop ? "cropped" : "whole"),
});

const lit = (crop, ramps) => layered(new MeshLambertMaterial({ vertexColors: true }), crop, ramps);
const glassy = (crop, ramps) => layered(new MeshLambertMaterial({ vertexColors: true, transparent: true, depthWrite: false }), crop, ramps);
const masked = (crop, ramps) => Object.assign(glassy(crop, ramps), { colorWrite: false, depthWrite: true });
const overlay = (crop) => layered(new MeshLambertMaterial({ vertexColors: true, transparent: true }), crop);
const drawn = (geometry, material, renderOrder) => Object.assign(new Mesh(geometry, material), { renderOrder, frustumCulled: false });

const world = ([x, y, z]) => new Vector3(x, z, y);

export class View {
  constructor(canvas) {
    this.renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true });
    this.renderer.outputColorSpace = LinearSRGBColorSpace;
    this.camera = new OrthographicCamera();
    this.raycaster = new Raycaster();
    this.side = new HemisphereLight(0xffffff, 0xffffff, Math.PI);
    this.side.color.setScalar(SIDE_LIGHT.bright);
    this.side.groundColor.setScalar(SIDE_LIGHT.dark);
    this.solid = lit();
    this.glass = glassy();
    this.front = overlay();
    this.mask = masked();
    this.paper = layered(new MeshBasicMaterial());
    this.ink = new ShaderMaterial({ vertexShader: INK_VERTEX, fragmentShader: INK_FRAGMENT, side: DoubleSide, uniforms: { ink: { value: [0, 0, 0] }, pixel: { value: new Vector2() } } });
    this.behind = { value: null };
    this.canvasSize = { value: new Vector2() };
    this.pixels = { value: 1 };
    this.ripples = this.ripple({ value: Infinity });
    this.house = this.group();
    this.picks = this.group();
    this.shell = new Group();
    this.walls = [];
    this.scene = new Scene().add(this.side, new DirectionalLight(0xffffff, TOP_LIGHT * Math.PI), this.house);
  }

  group() {
    const group = new Group();
    group.matrixAutoUpdate = false;
    group.matrix.copy(PLAN);
    return group;
  }

  ripple(crop) {
    return new ShaderMaterial({ vertexShader: RIPPLE_VERTEX, fragmentShader: RIPPLE_FRAGMENT, vertexColors: true, transparent: true, blending: NoBlending, uniforms: { crop, behind: this.behind, size: this.canvasSize, scale: this.pixels } });
  }

  rippled(sketch, material) {
    const mesh = drawn(sketch.rippled.geometry(), material, 1);
    mesh.onBeforeRender = () => {
      if (this.copied) return;
      this.copied = true;
      this.renderer.copyFramebufferToTexture(this.behind.value, CORNER);
    };
    return mesh;
  }

  veil({ sketch, reveal, seeThrough }) {
    const faded = [glassy(), glassy()];
    const [body, clear, lines] = [drawn(sketch.opaque.geometry(), this.solid, 4), drawn(sketch.clear.geometry(), faded[1], 4), drawn(sketch.edgeGeometry(), this.ink, 3)];
    const mask = drawn(body.geometry, this.mask, 3);
    return { reveal, seeThrough, shown: 1, faded, body, clear, mask, whole: this.solid, meshes: [body, clear, lines, mask] };
  }

  load({ sketch, walls, veils, radius, tall }) {
    for (const { geometry } of [this.opaque, this.clear, this.wavy, this.handles, this.lines, ...this.shell.children, ...(this.veils ?? []).flatMap(({ meshes }) => meshes), ...this.picks.children].filter(Boolean)) geometry.dispose();
    for (const { materials } of this.walls) Object.values(materials).forEach((material) => material.dispose());
    for (const { faded } of this.veils ?? []) faded.forEach((material) => material.dispose());
    this.reach = (radius + tall) * 3;
    this.centres = sketch.clear.centres;
    this.order = undefined;
    this.furnished = sketch.furnished;
    this.opaque = drawn(sketch.opaque.geometry(), this.solid, 0);
    this.clear = drawn(sketch.clear.geometry(), this.glass, 2);
    this.clear.geometry.setIndex(Array.from(sketch.clear.bias, (_, i) => i));
    this.lines = drawn(sketch.edgeGeometry(), this.ink, 3);
    this.wavy = this.rippled(sketch, this.ripples);
    this.handles = drawn(sketch.front.geometry(), this.front, 1.5);
    this.veils = veils.map((veil) => this.veil(veil));
    this.walls = walls.map((wall) => {
      const crop = { value: wall.tall + wall.sketch.base };
      const slopes = Array.from({ length: MOST_RAMPS }, (_, i) => wall.ramps?.[i] ?? { plane: [0, 0, 1e6] });
      const ramps = wall.ramps?.length ? { plane: { value: slopes.map(({ plane }) => new Vector3(...plane)) }, low: { value: slopes.map(() => crop.value) } } : undefined;
      const materials = { whole: lit(crop, ramps), rippled: this.ripple(crop), front: overlay(crop), clear: glassy(crop, ramps), faded: glassy(crop, ramps), mask: masked(crop, ramps) };
      const parts = [
        [drawn(wall.sketch.opaque.geometry(), materials.whole, wall.reveal ? 4 : 0), "whole"],
        [this.rippled(wall.sketch, materials.rippled), "rippled"],
        [drawn(wall.sketch.front.geometry(), materials.front, 1.5), "front"],
        [drawn(wall.sketch.clear.geometry(), materials.clear, 2), "clear"],
      ].filter(([{ geometry }]) => geometry.attributes.position.count);
      const body = parts[0][0];
      const mask = wall.reveal && drawn(body.geometry, materials.mask, 3);
      return { ...wall, crop, low: ramps?.low, materials, parts, meshes: [...parts.map(([mesh]) => mesh), ...(mask ? [mask] : [])], shown: 1, faded: [materials.faded, materials.clear], body, mask, whole: materials.whole };
    });
    this.settled = false;
    this.begun = false;
    this.shell.clear().add(...this.walls.flatMap(({ meshes }) => meshes));
    this.house.clear().add(this.opaque, this.clear, this.wavy, this.handles, this.lines, this.shell, ...this.veils.flatMap(({ meshes }) => meshes));
    this.picks.clear().add(...sketch.picks.map(({ geometry, ...pick }) => Object.assign(new Mesh(geometry), { userData: pick })));
    this.picks.updateMatrixWorld(true);
  }

  aim({ right, down, ray }, target, scale, [width, height]) {
    const { camera, side } = this;
    this.size = [width, height];
    this.ray = ray;
    const [x, y, z] = [world(right), world(down).negate(), world(ray)];
    camera.quaternion.setFromRotationMatrix(new Matrix4().makeBasis(x, y, z));
    camera.position.copy(world(target)).addScaledVector(z, this.reach);
    const [w, h] = [width / 2 / scale, height / 2 / scale];
    Object.assign(camera, { left: -w, right: w, top: h, bottom: -h, near: 0, far: 2 * this.reach });
    camera.updateProjectionMatrix();
    camera.updateMatrixWorld();
    side.position.copy(x);
  }

  cropped({ outward, tall }) {
    if (!outward) return false;
    const facing = outward[0] * this.ray[0] + outward[1] * this.ray[1];
    return facing > 0 && tall * facing > HIDDEN_DEPTH * this.ray[2];
  }

  faces({ facing: [x, y] }) {
    return x * this.ray[0] + y * this.ray[1] > REVEAL * Math.hypot(this.ray[0], this.ray[1]);
  }

  unveil(lineArt, share) {
    let moving = false;
    for (const veil of [...this.veils, ...this.walls.filter(({ reveal }) => reveal)]) {
      const goal = !lineArt && this.faces(veil.reveal) ? veil.reveal.opacity : 1;
      veil.shown += Math.max(-share, Math.min(share, goal - veil.shown));
      moving ||= veil.shown !== goal;
      const see = !lineArt && veil.shown < 1;
      veil.mask.visible = see && veil.shown > 0 && veil.body.visible;
      if (lineArt) continue;
      for (const material of veil.faded) material.opacity = veil.shown;
      if (veil.clear) veil.clear.material = veil.faded[1];
      veil.body.material = see ? veil.faded[0] : veil.whole;
      veil.body.visible &&= veil.shown > 0;
    }
    return moving;
  }

  cutaway(share) {
    let moving = false;
    for (const wall of this.walls.filter(({ fixed }) => !fixed)) {
      const goal = wall.tall * (this.cropped(wall) ? CROP : 1);
      const step = share === undefined ? wall.tall : wall.tall * (1 - CROP) * share;
      wall.crop.value += Math.max(-step, Math.min(step, goal - wall.crop.value));
      moving ||= wall.crop.value !== goal;
    }
    for (const { low, ramps } of this.walls) if (low) ramps.forEach(({ outer }, i) => { low.value[i] = this.walls.find(({ sketch }) => sketch === outer).crop.value; });
    return moving;
  }

  sort(count) {
    const depth = ({ centre }) => centre.reduce((sum, v, i) => sum + v * this.ray[i], 0);
    const order = this.centres.slice(0, count).map((face) => [depth(face), face]).sort(([a], [b]) => a - b).map(([, face]) => face);
    if (order.length === this.order?.length && order.every((face, i) => face === this.order[i])) return;
    this.order = order;
    const { index } = this.clear.geometry;
    let at = 0;
    for (const { first, count } of order) for (let i = 0; i < count; i++) index.array[at++] = first + i;
    index.needsUpdate = true;
    this.clear.geometry.setDrawRange(0, at);
  }

  draw({ style, paper, ink }) {
    const { renderer } = this;
    if (renderer.getContext().isContextLost()) return false;
    const lineArt = style === "line-art";
    const solid = style === "solid";
    const [width, height] = this.size;
    const [pw, ph] = [Math.round(width * devicePixelRatio), Math.round(height * devicePixelRatio)];
    if (renderer.domElement.width !== pw || renderer.domElement.height !== ph) renderer.setSize(pw, ph, false);
    this.opaque.material = lineArt ? this.paper : this.solid;
    this.clear.material = lineArt ? this.paper : this.glass;
    this.wavy.material = lineArt ? this.paper : this.ripples;
    this.wavy.visible = !solid;
    this.lines.visible = lineArt;
    this.handles.material = lineArt ? this.paper : this.front;
    this.handles.visible = !solid;
    for (const { always, materials, parts } of this.walls) {
      for (const [mesh, part] of parts) Object.assign(mesh, { visible: solid || always, material: lineArt ? this.paper : materials[part] });
    }
    for (const { seeThrough, meshes: [body, clear, lines] } of this.veils) {
      body.visible = clear.visible = !(seeThrough && solid);
      body.material = clear.material = this.paper;
      lines.visible = lineArt;
    }
    this.solidWalls = solid;
    this.opaque.geometry.setDrawRange(0, solid ? this.furnished.vertices : Infinity);
    const now = performance.now();
    const share = Math.min(now - this.stepped, 32) / CROP_MS;
    this.stepped = now;
    const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const fading = this.unveil(lineArt, this.begun && !still ? share : 1);
    const cutting = solid && this.cutaway(this.settled && !still ? share : undefined);
    this.begun = true;
    this.settled = solid;
    this.paper.color.setRGB(...rgb(paper));
    this.ink.uniforms.ink.value = rgb(ink);
    this.ink.uniforms.pixel.value.set(LINE_WIDTH / width, LINE_WIDTH / height);
    this.sort(solid ? this.furnished.faces : undefined);
    if (this.canvasSize.value.x !== pw || this.canvasSize.value.y !== ph) {
      this.behind.value?.dispose();
      this.behind.value = new FramebufferTexture(pw, ph);
      this.canvasSize.value.set(pw, ph);
    }
    this.pixels.value = pw / (this.camera.right - this.camera.left);
    this.copied = false;
    renderer.render(this.scene, this.camera);
    return fading || cutting;
  }

  project(at) {
    const { x, y } = world(at).project(this.camera);
    return [((x + 1) / 2) * this.size[0], ((1 - y) / 2) * this.size[1]];
  }

  under([x, y]) {
    this.raycaster.setFromCamera(new Vector2((2 * x) / this.size[0], (-2 * y) / this.size[1]), this.camera);
    const hidden = ({ fixed, outward, crop }, height) => (fixed ? !outward || outward[0] * this.ray[0] + outward[1] * this.ray[1] <= 0 : this.solidWalls && height > crop.value);
    const cropped = (opening, height) => this.walls.some((wall) => wall.owned.includes(opening) && hidden(wall, height));
    return this.raycaster.intersectObjects(this.picks.children, false).filter(({ object, point }) => !cropped(object.userData.ref, point.y)).map(({ object }) => object.userData);
  }

  ground() {
    const spot = this.raycaster.ray.intersectPlane(FLOOR, new Vector3());
    return spot && [spot.x, spot.z];
  }
}
