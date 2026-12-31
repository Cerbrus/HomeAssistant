import { readFileSync } from "node:fs";
import { chromium } from "playwright";
import { sampleStates } from "../states.mjs";

const ORIGIN = "http://house.test";
const HOUSE = new URL("../../../www/house/", import.meta.url);
const PAGE = '<!doctype html><meta charset="utf-8"><body style="margin:0"><house-card></house-card>';
const read = (name) => JSON.parse(readFileSync(new URL(name, HOUSE), "utf8"));

export async function open([width, height], cardFile, script, names, scale) {
  const house = read("house.json");
  for (const area of house.floors.flatMap(({ areas = [] }) => areas)) area.name = names[area.name] ?? area.name;
  const devices = read("devices.json");
  const files = { "/house/house.json": house, "/house/devices.json": devices, "/house/models.json": read("models.json") };
  const badges = Object.values(devices.floors).flatMap(({ badges = [] }) => badges);

  const browser = await chromium.launch({ args: ["--enable-gpu", "--ignore-gpu-blocklist", "--enable-unsafe-swiftshader", `--force-device-scale-factor=${scale}`, `--window-size=${width},${height}`] });
  const page = await browser.newPage({ viewport: null });
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => /error|warn/.test(message.type()) && errors.push(message.text().slice(0, 300)));
  await page.route(`${ORIGIN}/**`, (route) => {
    const path = new URL(route.request().url()).pathname;
    if (path === "/") return route.fulfill({ contentType: "text/html", body: PAGE });
    if (path === "/house-card.js") return route.fulfill({ contentType: "text/javascript", body: readFileSync(cardFile) });
    if (path.startsWith("/house/textures/")) return route.fulfill({ contentType: "image/webp", body: readFileSync(new URL(path.slice("/house/".length), HOUSE)) });
    return files[path] ? route.fulfill({ json: files[path] }) : route.fulfill({ status: 404, body: "Not found" });
  });
  await page.addInitScript(script);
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
  }, sampleStates(badges.map(({ entity }) => entity)));
  await page.waitForFunction(() => document.querySelector("house-card").probe().ready, undefined, { timeout: 60000 });
  await page.waitForTimeout(400);
  const button = async (name) => {
    await page.locator("house-card button:not(.badge)", { hasText: name }).filter({ visible: true }).first().click();
    await page.waitForTimeout(900);
  };
  return { browser, page, errors, button };
}
