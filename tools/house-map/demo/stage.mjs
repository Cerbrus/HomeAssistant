import { readFileSync } from "node:fs";
import { chromium } from "playwright";

const ORIGIN = "http://house.test";
const PAGE = '<!doctype html><meta charset="utf-8"><body style="margin:0"><house-card></house-card>';
const SKY = { state: "sunny", attributes: { cloud_coverage: 0 } };

export async function open([width, height], cardFile, script, shown, scale) {
  const read = (name) => JSON.parse(readFileSync(`${shown}/${name}`, "utf8"));
  const devices = read("house/devices.json");
  const files = { "/house/house.json": read("house/house.json"), "/house/devices.json": devices, "/house/models.json": read("house/models.json") };
  const badges = Object.values(devices.floors).flatMap(({ badges = [] }) => badges);
  const entities = Object.fromEntries(badges.map(({ id, entity }) => [id, entity]));
  const sky = devices.lighting?.clouds;
  const states = { ...read("states.json"), ...(sky && { [sky]: { entity_id: sky, ...SKY } }) };

  const browser = await chromium.launch({ args: ["--enable-gpu", "--ignore-gpu-blocklist", "--enable-unsafe-swiftshader", `--force-device-scale-factor=${scale}`, `--window-size=${width},${height}`] });
  const page = await browser.newPage({ viewport: null });
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => /error|warn/.test(message.type()) && errors.push(message.text().slice(0, 300)));
  await page.route(`${ORIGIN}/**`, (route) => {
    const path = new URL(route.request().url()).pathname;
    if (path === "/") return route.fulfill({ contentType: "text/html", body: PAGE });
    if (path === "/house-card.js") return route.fulfill({ contentType: "text/javascript", body: readFileSync(cardFile) });
    if (path.startsWith("/house/textures/")) return route.fulfill({ contentType: "image/webp", body: readFileSync(`${shown}${path}`) });
    return files[path] ? route.fulfill({ json: files[path] }) : route.fulfill({ status: 404, body: "Not found" });
  });
  await page.addInitScript(`window.entities = ${JSON.stringify(entities)};\n${script}`);
  await page.goto(`${ORIGIN}/`);
  await page.addScriptTag({ type: "module", url: "/house-card.js" });
  await page.evaluate((states) => {
    const card = document.querySelector("house-card");
    card.setConfig({ type: "custom:house-card", house: "/house/house.json", devices: "/house/devices.json" });
    card.hass = {
      states, config: { latitude: 52.1, longitude: 5.1 },
      formatEntityAttributeValue: ({ attributes }, name) => `${attributes[name]}${{ temperature: " °C", current_temperature: " °C", current_position: "%" }[name] ?? ""}`,
      formatEntityState: ({ state, attributes }) => [state, attributes.unit_of_measurement].filter(Boolean).join(" "),
    };
  }, states);
  await page.waitForFunction(() => document.querySelector("house-card").probe().ready, undefined, { timeout: 60000 });
  await page.waitForTimeout(400);
  const button = async (name) => {
    await page.locator("house-card button:not(.badge)", { hasText: name }).filter({ visible: true }).first().click();
    await page.waitForTimeout(900);
  };
  return { browser, page, errors, button };
}
