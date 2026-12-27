import { readFileSync, writeFileSync } from "node:fs";
import { open } from "./stage.mjs";

const EXPECTED = new URL("./check.txt", import.meta.url);
const fallback = ({ page, errors }) => page.evaluate(() => {
  const { card } = window.orbit;
  const shown = [...card.shadowRoot.querySelectorAll(".plan-zoom svg")].some((svg) => svg.getBoundingClientRect().width > 0);
  return `our view ${card.hasAttribute("orbit") || card.shadowRoot.querySelector(".orbit-canvas") ? "on" : "off"}, the card's view ${shown ? "on" : "off"}`;
}).then((views) => `${views}; ${errors.map((error) => error.split("\n")[0]).join(" | ")}`);
const broken = async (card, sabotage) => {
  const stage = await open(1310, 760, card);
  await stage.page.evaluate(sabotage);
  await stage.button("First");
  const result = await fallback(stage);
  await stage.browser.close();
  return result;
};
const fallbacks = Promise.all([
  broken((source) => source.replaceAll("_furnitureControl", "_renamed"), () => {}),
  broken(undefined, () => { window.orbit.view.load = () => { throw new Error("test"); }; }),
]);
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

const styles = () => page.locator('.view-segment[aria-label="Appearance"] button').evaluateAll((all) => all.filter((one) => one.offsetWidth).map((one) => one.textContent.trim() + (one.ariaPressed === "true" ? " (on)" : "")).join(", "));

note("styles:", await styles());
await button("Transparent");
note("styles after a choice:", await styles());
for (const name of ["Ground", "First", "Attic", "House"]) {
  await button(name);
  note(name, await page.evaluate(() => `${window.orbit.card.shadowRoot.querySelectorAll(".area-label").length} labels, ${window.orbit.anchors.length} markers`));
}

await button("Ground");
await aim(0, 35);
await tap("radiator at the back", 167, 358, 30);
await aim(180, 60);
await tap("window in front of the radiator, from the other side", 260, 358, 45);
await button("Solid");
await aim(180, 35);
await page.waitForTimeout(500);
await tap("back window behind its brick sill", 167, 330, 75);
await button("Transparent");
await aim(180, 60);
await button("First");
note("turn and tilt stay, centre moves up:", await camera());
await aim(0, 35);
for (const id of ["light-bedroom", "light-office", "fan-toilet", "pi-hole-2", "printer"]) await marker(id);
await tap("floor heating", 400, 930, 1);
await aim(0, 90);
await tap("desk without an entity", 100, 750, 74);
await button("Attic");
await aim(0, 35);
for (const id of ["switch-attic", "access-point-attic"]) await marker(id);

await button("Solid");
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
await aim(0, 35);
const seen = () => page.locator(".item[data-id]").evaluateAll((all) => all.filter((item) => item.style.visibility !== "hidden").map((item) => item.dataset.id.replace("house-", "")).join(" "));
for (const name of ["Attic", "First", "Ground", "Roof"]) {
  await page.locator(".orbit-slice .mark", { hasText: name }).click();
  await page.waitForTimeout(600);
  note(`cut at ${name}:`, await page.locator(".orbit-slice .knob").getAttribute("aria-valuetext"), "-", await seen());
  if (name === "First") await marker("house-light-office");
  if (name === "Ground") await tap("window of the first floor, cut away", 100, 980, 400);
}
const rail = await page.locator(".orbit-slice").boundingBox();
await page.mouse.move(rail.x + 17, rail.y + 10);
await page.mouse.down();
await page.mouse.move(rail.x + 17, rail.y + 98, { steps: 4 });
await page.mouse.up();
note("slider halfway:", await page.locator(".orbit-slice .knob").getAttribute("aria-valuetext"));
const look = async (name, view) => {
  const at = await page.locator(`.view-cube .spot[data-view="${view}"]`).evaluate((spot) => {
    const { a, d, e, f } = spot.getScreenCTM();
    const corners = spot.getAttribute("d").split("Z")[0].slice(1).split("L").map((corner) => corner.split(" ").map(Number));
    const [x, y] = [0, 1].map((k) => corners.reduce((sum, corner) => sum + corner[k] / corners.length, 0));
    return [a * x + e, d * y + f];
  });
  await page.mouse.click(...at);
  await settled();
  await page.waitForTimeout(100);
  note("cube", `${name}:`, await page.evaluate(() => [window.orbit.camera.turn, window.orbit.camera.tilt].map(Math.round).join(" ")));
};
await look("corner", "1 1 1");
await look("top edge", "0 1 1");
await look("upright edge", "1 1 0");
await look("face", "1 0 0");
await look("top edge of that face", "1 0 1");
await look("top", "0 0 1");
await button("Transparent");

await button("Ground");
await page.locator('button[aria-label="Reset view"]').click();
await settled();
note("reset:", await camera());
note("styles after a reset:", await styles());
note("slider after a reset:", await page.locator(".orbit-slice .knob").getAttribute("aria-valuetext"));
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

await page.evaluate(() => {
  Object.assign(window.orbit.camera, { zoom: 3, tilt: 20, target: [340, 960, 20] });
  window.orbit.draw();
});
const spot = () => page.evaluate(() => {
  window.orbit.aim();
  return window.orbit.view.project([340, 600, 100]);
});
const middle = [left + width / 2, top + height / 2];
const press = async (button, ...steps) => {
  await page.mouse.move(...middle);
  await page.mouse.down({ button });
  for (const step of steps) await page.mouse.move(middle[0] + step, middle[1]);
};
await press("left", 6, 40);
await page.mouse.up();
await press("middle", 6);
const [before] = await spot();
await page.mouse.move(middle[0] + 7, middle[1]);
note("view after moving the mouse 1 px sideways:", `${Math.round((await spot())[0] - before)} px`);
await page.mouse.up({ button: "middle" });
await settled();

await button("2D");
note("3D in the 2D view:", await page.evaluate(() => (window.orbit.card.hasAttribute("orbit") ? "on" : "off")));
note("styles in 2D:", await styles());
await button("3D");
note("stored:", await page.evaluate(() => Object.keys(localStorage).sort().join(" ")));
note("errors:", errors.join(" | ") || "none");
await browser.close();

const [renamed, failing] = await fallbacks;
note("a hook is gone:", renamed);
note("an error while drawing:", failing);

const result = `${lines.join("\n")}\n`;
if (process.argv.includes("--update")) writeFileSync(EXPECTED, result);
const expected = readFileSync(EXPECTED, "utf8").replaceAll("\r\n", "\n").split("\n");
const changed = result.split("\n").flatMap((line, i) => (line === expected[i] ? [] : [`expected ${expected[i]}\n     got ${line}`]));
console.log(changed.join("\n") || "house map: no differences");
process.exitCode = changed.length ? 1 : 0;
