import { readFileSync, writeFileSync } from "node:fs";
import { open } from "./stage.mjs";

const EXPECTED = new URL("./check.txt", import.meta.url);
const { browser, page, errors, settled, button } = await open(1310, 760);
const lines = [];
const note = (...parts) => lines.push(parts.join(" "));
const calls = () => page.evaluate(() => window.calls.splice(0).join(", ") || "nothing");
const camera = () => page.evaluate(() => {
  const { turn, tilt, zoom, target } = window.orbit.camera;
  return [turn, tilt, zoom, ...target].map((value) => +value.toFixed(1)).join(" ");
});
const aim = (turn, tilt) => page.evaluate(([turn, tilt]) => {
  window.orbit.halt();
  Object.assign(window.orbit.camera, { turn, tilt, ...window.orbit.home() });
  window.orbit.draw();
}, [turn, tilt]);
const tap = async (name, ...point) => {
  const at = await page.evaluate((point) => {
    const { left, top } = window.orbit.canvas.getBoundingClientRect();
    const [x, y] = window.orbit.view.project(point);
    return [left + x, top + y];
  }, point);
  await page.mouse.click(...at);
  await page.waitForTimeout(350);
  note("tap", `${name}:`, await calls());
};
const marker = async (id) => {
  const box = await page.locator(`.item[data-id="${id}"]`).boundingBox();
  await page.mouse.click(box.x + box.width / 2, box.y + 14);
  await page.waitForTimeout(350);
  note("marker", `${id}:`, await calls());
};
const visibility = (id) => page.locator(`.item[data-id="${id}"]`).evaluate((item) => item.style.visibility || "visible");

for (const name of ["Ground", "First", "Attic", "House"]) {
  await button(name);
  note(name, await page.evaluate(() => `${window.orbit.card.shadowRoot.querySelectorAll(".area-label").length} labels, ${window.orbit.anchors.length} markers`));
}

await button("Ground");
await aim(0, 35);
await tap("radiator at the back", 167, 358, 30);
await aim(180, 60);
await tap("window in front of the radiator, from the other side", 260, 358, 45);
await button("First");
note("turn and tilt stay, centre moves up:", await camera());
await aim(0, 35);
for (const id of ["light-bedroom", "light-office", "fan-toilet", "pi-hole-2", "printer"]) await marker(id);
await tap("floor heating", 531, 910, 1);
await aim(0, 90);
await tap("desk without an entity", 100, 750, 74);
await button("Attic");
await aim(0, 35);
for (const id of ["switch-attic", "access-point-attic"]) await marker(id);

await button("Solid walls");
await button("House");
await aim(0, 35);
for (const id of ["house-shutter-front", "house-i12"]) await marker(id);
await tap("front window", 100, 980, 120);
await tap("side wall in front of the back window", 10, 330, 142);
await tap("roof", 340, 900, 640);
note("back shutter seen from the front:", await visibility("house-shutter-back"));
await aim(180, 35);
await tap("back window", 100, 330, 120);
note("front entrance light seen from the back:", await visibility("house-i12"));
await button("Normal");

await button("Ground");
await page.locator('button[aria-label="Reset view"]').click();
await settled();
note("reset:", await camera());
const { left, top, width, height } = await page.evaluate(() => {
  const { left, top, width, height } = window.orbit.canvas.getBoundingClientRect();
  return { left, top, width, height };
});
await page.mouse.move(left + width / 2, top + height / 2);
await page.mouse.down();
await page.mouse.move(left + width / 2 + 200, top + height / 2 + 60, { steps: 8 });
await page.mouse.up();
await settled();
note("drag:", await camera());

await button("2D");
note("3D in the 2D view:", await page.evaluate(() => (window.orbit.card.hasAttribute("orbit") ? "on" : "off")));
await button("3D");
note("stored:", await page.evaluate(() => Object.keys(localStorage).sort().join(" ")));
note("errors:", errors.join(" | ") || "none");
await browser.close();

const result = `${lines.join("\n")}\n`;
if (process.argv.includes("--update")) writeFileSync(EXPECTED, result);
const expected = readFileSync(EXPECTED, "utf8").replaceAll("\r\n", "\n").split("\n");
const changed = result.split("\n").flatMap((line, i) => (line === expected[i] ? [] : [`expected ${expected[i]}\n     got ${line}`]));
console.log(changed.join("\n") || "house map: no differences");
process.exitCode = changed.length ? 1 : 0;
