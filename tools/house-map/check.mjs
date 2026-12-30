import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { house, open } from "./stage.mjs";

const EXPECTED = new URL("./check.txt", import.meta.url);
const [card, ...options] = process.argv.slice(2);
if (!card) {
  console.error("usage: npm run check -- <folder of the House Card repository> [--update]");
  process.exit(2);
}
const lines = [];
for (const { id, walls = [], openings = [], areas = [], lamps = [], furniture = [] } of house.floors) {
  const kinds = new Map();
  for (const { type } of furniture) kinds.set(type, (kinds.get(type) ?? 0) + 1);
  lines.push(`${id}: ${walls.length} walls, ${openings.length} openings, ${areas.length} areas, ${lamps.length} lamps, ${furniture.length} pieces`);
  lines.push(`  ${[...kinds].sort(([a], [b]) => (a < b ? -1 : 1)).map(([type, count]) => (count > 1 ? `${type} ${count}x` : type)).join(", ")}`);
}

const { browser, errors, press, state } = await open(card, 1600, 900);
const floors = house.floors.map(({ short }) => short);
const note = async (what) => {
  const { view, floor, style, slider, doors, badges } = await state();
  lines.push(`${what}: ${view}, ${floor}, ${style}, slider ${slider}, ${doors.length} doors open, markers ${badges.join(" ") || "none"}`);
};
await note("start");
for (const floor of floors) {
  await press(floor);
  await note(`3D ${floor}`);
}
await press("Ground");
await press("Open doors");
await note("doors open");
await press("Open doors");
await note("doors closed");
for (const style of ["Transparent", "Outline", "Wireframe", "Solid"]) {
  await press(style);
  await note(style);
}
await press("2D");
for (const floor of floors.filter((short) => short !== "Roof")) {
  await press(floor);
  await note(`2D ${floor}`);
}
lines.push(`errors: ${errors.join(" | ") || "none"}`);
await browser.close();

const result = `${lines.join("\n")}\n`;
if (options.includes("--update")) {
  writeFileSync(EXPECTED, result);
  console.log("check.txt updated");
} else {
  const expected = existsSync(EXPECTED) ? readFileSync(EXPECTED, "utf8").replaceAll("\r\n", "\n").split("\n") : [];
  const now = result.split("\n");
  const missing = expected.filter((line) => !now.includes(line)), added = now.filter((line) => !expected.includes(line));
  for (const line of missing) console.log(`- ${line}`);
  for (const line of added) console.log(`+ ${line}`);
  console.log(missing.length || added.length ? "house map: differences" : "house map: no differences");
  if (missing.length || added.length) process.exitCode = 1;
}
