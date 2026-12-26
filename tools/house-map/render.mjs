import { mkdirSync, readFileSync } from "node:fs";
import { config, open } from "./stage.mjs";

const [, , list, style = "Normal"] = process.argv;
const { browser, page, errors, button } = await open(1100, 800);
if (style !== "Normal") await button(style);
mkdirSync(new URL("./build/shots", import.meta.url), { recursive: true });
let current;
for (const { name, floor, turn, tilt, zoom, target } of JSON.parse(readFileSync(list, "utf8"))) {
  if (floor !== current) await button(config.floors.find(({ id }) => id === floor).short);
  current = floor;
  await page.evaluate((view) => {
    window.orbit.halt();
    Object.assign(window.orbit.camera, view);
    window.orbit.draw();
  }, { turn, tilt, zoom, target });
  await page.waitForTimeout(200);
  await page.screenshot({ path: `build/shots/${name}.png` });
}
await browser.close();
if (errors.length) console.log(errors.join("\n"));
