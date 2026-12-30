import { mkdirSync, readFileSync } from "node:fs";
import { house, open } from "./stage.mjs";

const [, , card, list, style = "Solid"] = process.argv;
const { browser, page, errors, press } = await open(card, 1356, 856);
await press(style);
mkdirSync(new URL("./build/shots", import.meta.url), { recursive: true });
let current;
for (const { name, floor, turn, tilt, zoom, target, time = null, doors = false } of JSON.parse(readFileSync(list, "utf8"))) {
  if (floor !== current) await press(house.floors.find(({ id }) => id === floor).short);
  current = floor;
  if (doors !== (await page.evaluate(() => document.querySelector("house-card").probe().doors.length > 0))) await press("Open doors");
  await page.evaluate((pose) => document.querySelector("house-card").pose(pose), { turn, tilt, zoom, target, time, lighting: time !== null });
  await page.waitForTimeout(1300);
  await page.screenshot({ path: `build/shots/${name}.png`, clip: { x: 256, y: 56, width: 1100, height: 800 } });
}
await browser.close();
if (errors.length) console.log(errors.join("\n"));
