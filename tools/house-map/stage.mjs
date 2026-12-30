import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { sampleStates } from "./states.mjs";

const HOUSE = new URL("../../www/house/", import.meta.url);
const read = (name) => JSON.parse(readFileSync(new URL(name, HOUSE), "utf8"));

export const house = read("house.json");
export const devices = read("devices.json");

export async function open(card, width, height, engine = "chromium") {
  const { open: stage } = await import(pathToFileURL(resolve(card, "tools/stage.ts")));
  const opened = await stage({ width, height, engine, house: fileURLToPath(HOUSE).replace(/[\\/]$/, "") });
  const { page, show, settle, probe } = opened;
  const badges = Object.values(devices.floors).flatMap(({ badges = [] }) => badges);
  await page.evaluate((hass) => Object.assign(window, { hass }), { config: { latitude: 52.1, longitude: 5.1 }, states: sampleStates(badges.map(({ entity }) => entity)) });
  await show({ type: "custom:house-card", house: "/house/house.json", devices: "/house/devices.json" });
  await page.waitForFunction(() => document.querySelector("house-card").probe().ready, undefined, { timeout: 60000 });
  await settle();
  return { ...opened, state: async () => JSON.parse(await probe()) };
}
