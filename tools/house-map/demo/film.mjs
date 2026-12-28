import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { once } from "node:events";
import { spawn } from "node:child_process";
import { config, open } from "../stage.mjs";

const FPS = 60;
const SIZE = [1280, 720];
const NAMES = new URL("../build/names.json", import.meta.url);
const read = (name) => readFileSync(new URL(name, import.meta.url), "utf8");
const script = `window.icons = ${read("./icons.json")};\n${read("./page.js")}\n`;
const overlay = read("./overlay.html").trim();

if (!existsSync(NAMES)) throw new Error('build/names.json is missing. It says which room names the video replaces: {"Real name": "Shown name"}, or {} for none.');
const names = JSON.parse(readFileSync(NAMES, "utf8"));
for (const area of config.floors.flatMap(({ areas = [] }) => areas)) area.name = names[area.name] ?? area.name;

const COLOURS = ["-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"];
const encode = (file) => spawn("ffmpeg", [
  "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", `${FPS}`, "-i", "-",
  "-vf", "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p", ...COLOURS,
  "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-threads", "4", file,
], { stdio: ["pipe", "inherit", "inherit"] });

const smooth = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * t * (t * (6 * t - 15) + 10));
export const mix = (a, b, t) => a + (b - a) * t;
export const span = (t, from, to) => smooth((t - from) / (to - from));

class Hand {
  constructor(page, stage, moves) {
    Object.assign(this, { page, stage, x: 1000, y: 760, pressed: -9, held: false });
    this.moves = moves.map(({ t, slow = 0.7, ...move }) => ({ ...move, from: t - slow, to: t }));
    this.first = this.moves[0]?.from ?? Infinity;
  }

  async play(t) {
    for (const move of this.moves) {
      if (move.done || t < move.from) continue;
      if (move.arrived) await this.pull(move, t);
      else await this.go(move, t);
    }
  }

  async go(move, t) {
    const { mouse } = this.page;
    move.start ??= [this.x, this.y];
    move.point ??= await this.stage.at(move.target);
    const share = span(t, move.from, move.to);
    [this.x, this.y] = move.start.map((v, i) => mix(v, move.point[i], share));
    if (share < 1) return;
    move.arrived = true;
    this.pressed = t;
    await mouse.move(this.x, this.y);
    this.held = move.slide ?? move.drag;
    if (this.held) return mouse.down();
    move.done = true;
    return mouse.click(this.x, this.y);
  }

  async pull(move, t) {
    const { mouse } = this.page;
    const { slide, drag } = move;
    const end = slide ? slide.at(-1)[0] : move.to + drag.time;
    if (slide) {
      const next = Math.max(1, slide.findIndex(([time]) => time > t));
      const [[t0, from], [t1, to]] = t >= end ? slide.slice(-2) : slide.slice(next - 1, next + 1);
      [this.x, this.y] = await this.stage.at({ slider: mix(from, to, span(t, t0, t1)) });
    } else [this.x, this.y] = move.point.map((v, i) => v + drag.by[i] * span(t, move.to, end));
    await mouse.move(this.x, this.y);
    if (t < end) return;
    await mouse.up();
    this.held = false;
    move.done = true;
  }

  look(t, leave = Infinity) {
    return {
      x: this.x, y: this.y,
      seen: t < this.first ? 0 : Math.min(span(t, this.first, this.first + 0.25), t < leave ? 1 : 1 - span(t, leave, leave + 0.3)),
      press: this.held ? 1 : Math.max(0, 1 - (t - this.pressed) / 0.18),
      ripple: Math.min(1, (t - this.pressed) / 0.5),
    };
  }
}

const aim = async (page, moves, t) => {
  const camera = {};
  for (const move of moves) {
    const [from, to] = move.at;
    if (t < from || t > to + 1 / FPS) continue;
    move.start ??= await page.evaluate(() => structuredClone(window.orbit.camera));
    const share = move.linear ? Math.min(1, (t - from) / (to - from)) : span(t, from, to);
    for (const key of ["turn", "tilt"]) if (key in move) camera[key] = mix(move.start[key], move[key], share);
    if (move.aside) camera.aside = move.aside;
    if (move.zoom) camera.zoom = move.start.zoom * (move.zoom / move.start.zoom) ** share;
    if (move.target) camera.target = move.start.target.map((v, k) => mix(v, move.target[k], share));
  }
  return camera;
};

const caption = (captions, t) => {
  const text = captions.find(({ at: [from, to] }) => t >= from && t < to);
  if (!text) return { shown: 0 };
  const { at: [from, to], ...rest } = text;
  return { ...rest, shown: Math.min(span(t, from, from + 0.5), 1 - span(t, to - 0.4, to)) };
};

export async function shoot(scene, { scale, every = 1, video, pictures }) {
  const began = Date.now();
  const { browser, page, errors, button } = await open(...SIZE, (source) => script + source, { scale, native: true });
  await page.evaluate((overlay) => window.film.prepare(overlay), overlay);
  const cdp = await page.context().newCDPSession(page);
  const stage = {
    button,
    at: (target) => page.evaluate((target) => window.film.at(target), target),
    view: (camera) => page.evaluate((camera) => window.film.view(camera), camera),
    set: (...state) => page.evaluate((state) => window.film.set(...state), state),
    travel: (hours) => page.evaluate((hours) => window.film.travel(hours), hours),
    showTime: () => page.evaluate(() => window.film.showTime()),
    hideTools: () => page.evaluate(() => window.film.hideTools()),
    slideTo: (...cut) => page.evaluate((cut) => window.orbit.slideTo(...cut), cut),
  };
  await scene.setup(stage);
  await page.waitForTimeout(1500);
  await page.evaluate(() => window.film.start());

  const { length, camera = [], cursor = [], captions = [], events = [], leave } = scene;
  const hand = new Hand(page, stage, cursor);
  const moves = camera.map((move) => ({ ...move }));
  const waiting = [...events];
  const encoder = video && encode(video);
  const total = Math.round(length * FPS);
  for (let i = 0; i < total; i++) {
    const t = i / FPS;
    await hand.play(t);
    while (waiting.length && t >= waiting[0].t) await waiting.shift().run(stage);
    await scene.frame?.(stage, t);
    await page.evaluate((step) => window.film.step(...step), [1000 / FPS, await aim(page, moves, t), { ...caption(captions, t), ...hand.look(t, leave) }]);
    if (i % every) continue;
    const { data } = await cdp.send("Page.captureScreenshot", { format: "jpeg", quality: 98, optimizeForSpeed: true });
    const picture = Buffer.from(data, "base64");
    if (pictures) writeFileSync(`${pictures}-${String(i / every).padStart(3, "0")}.jpg`, picture);
    if (encoder && !encoder.stdin.write(picture)) await once(encoder.stdin, "drain");
  }
  const { drawn, lacking } = await page.evaluate(() => window.film.report());
  await browser.close();
  if (encoder) {
    encoder.stdin.end();
    const [code] = await once(encoder, "close");
    if (code) errors.push(`ffmpeg stopped with ${code}`);
  }
  if (drawn.join() !== SIZE.map((v) => v * scale).join(" x ")) errors.push("not every 3D picture is drawn at full size");
  if (lacking.length) errors.push(`icons missing from icons.json: ${lacking.join(", ")}`);
  console.log(`${scene.name}: ${total} frames, ${((Date.now() - began) / 1000).toFixed(0)} s, 3D drawn at ${drawn.join(", ")}, errors: ${errors.join(" | ") || "none"}`);
  if (errors.length) process.exitCode = 1;
}
