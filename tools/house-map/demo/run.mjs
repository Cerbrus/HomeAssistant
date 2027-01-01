import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync, readdirSync, rmSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { shoot } from "./film.mjs";
import { scenes } from "./scenes.mjs";

const AT_ONCE = 5;
const COLUMNS = 4;
const folder = fileURLToPath(new URL("../build/demo/", import.meta.url));
const shown = fileURLToPath(new URL("../build/shown", import.meta.url));
const house = fileURLToPath(new URL("../../../www/house", import.meta.url));
const card = join(process.argv[2] ?? "", "build/house-card.js");
if (!process.argv.includes("small") && !existsSync(card)) throw new Error("Give the folder of House Card, built with npm run build: npm run demo -- ../../../house-card");
const full = process.argv.includes("full");
const small = process.argv.includes("small");
const draft = process.argv.includes("draft");
const filming = full || draft;
const python = (script) => spawnSync("python", [fileURLToPath(new URL(script, import.meta.url)), folder], { stdio: "inherit" }).status;
const picked = process.argv.slice(2).filter((name) => /^\d/.test(name));
const chosen = small ? [] : scenes.filter(({ name }) => !picked.length || picked.some((start) => name.startsWith(start)));

mkdirSync(folder, { recursive: true });
if (chosen.length && spawnSync("node", ["tools/showcase.ts", house, card, shown], { cwd: process.argv[2], stdio: "inherit" }).status) throw new Error("The showcase tool of House Card could not strip the house");
const kind = filming ? ".mp4" : ".jpg";
for (const file of readdirSync(folder)) if (file.endsWith(kind) && chosen.some(({ name }) => file.startsWith(name))) rmSync(folder + file);

const queue = chosen.toSorted((a, b) => b.length - a.length);
await Promise.all(Array.from({ length: AT_ONCE }, async () => {
  while (queue.length) {
    const scene = queue.shift();
    const base = folder + scene.name;
    await shoot(scene, { card, shown, ...(filming ? { scale: full ? 3 : 1, video: `${base}.mp4` } : { scale: 1, every: 60, pictures: base }) });
    if (!filming) spawnSync("ffmpeg", ["-y", "-loglevel", "error", "-i", `${base}-%03d.jpg`, "-vf", `scale=640:-1,tile=${COLUMNS}x${Math.ceil(scene.length / COLUMNS)}`, "-frames:v", "1", `${folder}sheet-${scene.name}.jpg`], { stdio: "inherit" });
  }
}));
if (filming && !process.exitCode) process.exitCode = python("./join.py");
if ((full || small) && !process.exitCode) process.exitCode = python("./small.py");
