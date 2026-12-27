import { Vector4 } from "three";
import { rgb } from "./sketch.js";

const DOOR_LIMIT = 16;
const SWING_MS = 550;
const HOVERED = rgb("#35d46a");
const SHUT = [1, 0, 0, 0];

export const LIMB = `
attribute float limb; uniform vec4 pose[${DOOR_LIMIT}]; uniform vec2 hovered;
float capOf(float crop, float foot) { return limb < 0.0 && foot < crop ? 1e6 : crop; }
vec3 spun(vec3 way) {
  if (limb < 1.0) return way;
  vec4 door = pose[int(limb) - 1];
  return vec3(door.x * way.x - door.y * way.y, door.y * way.x + door.x * way.y, way.z);
}
vec3 moved(vec3 spot) { return limb < 1.0 ? spot : spun(spot) + vec3(pose[int(limb) - 1].zw, 0.0); }
float hoverOf() { return abs(limb - hovered.x - 0.5) < 0.1 ? hovered.y : 0.0; }
const vec3 HOVERED = vec3(${HOVERED.map((v) => v.toFixed(3)).join(", ")});
`;

const eased = (share) => share * share * (3 - 2 * share);
const poseOf = ({ at: [px, py], turn = 0, slide }, share) => {
  if (slide) return [1, 0, slide[0] * share, slide[1] * share];
  const angle = (turn * share * Math.PI) / 180;
  const [c, s] = [Math.cos(angle), Math.sin(angle)];
  return [c, s, px - px * c + py * s, py - px * s - py * c];
};

export class Swinging {
  constructor() {
    this.uniforms = { pose: { value: Array.from({ length: DOOR_LIMIT }, () => new Vector4(...SHUT)) }, hovered: { value: [-1, 0] } };
    this.doors = [];
    this.shares = new Map();
    this.wanted = new Set();
  }

  load(doors) {
    this.doors = doors;
    this.place();
  }

  place() {
    this.doors.forEach((door, i) => this.uniforms.pose.value[i].set(...poseOf(door, eased(this.shares.get(door.id) ?? 0))));
  }

  step(passed) {
    const moving = this.doors.filter(({ id }) => {
      const share = this.shares.get(id) ?? 0;
      const goal = this.wanted.has(id) ? 1 : 0;
      const step = passed / SWING_MS;
      this.shares.set(id, share + Math.max(-step, Math.min(step, goal - share)));
      return share !== goal;
    });
    if (moving.length) this.place();
    return moving;
  }

  ajar(id) {
    return this.shares.get(id) > 0;
  }

  moved(limb, [x, y, ...rest]) {
    if (limb < 1) return [x, y, ...rest];
    const { x: c, y: s, z, w } = this.uniforms.pose.value[Math.floor(limb) - 1];
    return [x * c - y * s + z, x * s + y * c + w, ...rest];
  }

  behind(index, ray) {
    const { front } = this.doors[index];
    if (!front) return false;
    const { x: c, y: s } = this.uniforms.pose.value[index];
    return (front[0] * c - front[1] * s) * ray[0] + (front[0] * s + front[1] * c) * ray[1] < 0;
  }

  hover({ mark, strength } = { mark: -1, strength: 0 }) {
    if (this.uniforms.hovered.value[0] === mark) return false;
    this.uniforms.hovered.value = [mark, strength];
    return true;
  }
}
