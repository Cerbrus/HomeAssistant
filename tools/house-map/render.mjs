import { mkdirSync, readFileSync } from "node:fs";
import { config, open } from "./stage.mjs";

const [, , list, style = "Solid"] = process.argv;
const { browser, page, errors, button } = await open(1100, 800);
await button(style);
mkdirSync(new URL("./build/shots", import.meta.url), { recursive: true });
let current;
for (const { name, floor, turn, tilt, zoom, target, time } of JSON.parse(readFileSync(list, "utf8"))) {
  if (floor !== current) await button(config.floors.find(({ id }) => id === floor).short);
  current = floor;
  await page.evaluate(([time, view]) => {
    window.orbit.lightUp(time !== undefined);
    window.orbit.travel(new Date(time ?? 0));
    window.orbit.halt();
    Object.assign(window.orbit.camera, view);
    window.orbit.draw();
  }, [time, { turn, tilt, zoom, target }]);
  await page.waitForTimeout(1300);
  await page.screenshot({ path: `build/shots/${name}.png` });
}
await browser.close();
if (errors.length) console.log(errors.join("\n"));
