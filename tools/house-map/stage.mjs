import { readFileSync } from "node:fs";
import { chromium, firefox } from "playwright";

const read = (name) => readFileSync(new URL(`./build/${name}`, import.meta.url), "utf8");
const PAGE = '<!doctype html><body style="margin:0;background:#1c1c1c;--primary-background-color:#1c1c1c;--card-background-color:#1c1c1c;--primary-text-color:#e1e1e1;--divider-color:#444"><easy-floorplan-card style="display:block"></easy-floorplan-card>';

export const config = JSON.parse(read("config.json")).views[0].cards[0];

const states = {};
const state = (entity_id, value, attributes = {}) => { states[entity_id] = { entity_id, state: value, attributes }; };
for (const { entity } of config.floors.flatMap((floor) => floor.items)) if (entity) state(entity, "on", { current_temperature: 21 });
state("climate.heating_zone", "heat", { current_temperature: 20.5, temperature: 21, hvac_action: "idle" });
state("sensor.dsmr_reading_electricity_currently_delivered", "0.234", { unit_of_measurement: "kW" });
state("alarm_control_panel.homebase", "Armed home");
state("sensor.boiler_supply_temperature", "35.0", { unit_of_measurement: "°C" });
state("sensor.solis_inverter_1002020226290079_solis_ac_output_total_power", "1240", { unit_of_measurement: "W" });
state("weather.forecast_home", "sunny", { cloud_coverage: 0 });
for (const side of ["front", "back"]) state(`cover.shutter_${side}`, "open", { current_position: 80 });

const FIREFOX_PREFS = { "widget.windows.window_occlusion_tracking.enabled": false, "privacy.reduceTimerPrecision": false };
const launch = (engine, shown, extra = []) => (engine === "firefox"
  ? firefox.launch({ headless: !shown, firefoxUserPrefs: FIREFOX_PREFS })
  : chromium.launch({ headless: !shown, args: [...extra, ...(shown ? [] : ["--enable-gpu", "--ignore-gpu-blocklist", "--enable-unsafe-swiftshader"])] }));

export async function open(width, height, card = (source) => source, { engine = "chromium", shown = false, scale = 1, native = false, watch = () => {} } = {}) {
  const browser = await launch(engine, shown, native ? [`--force-device-scale-factor=${scale}`, `--window-size=${width},${height}`] : []);
  const page = await browser.newPage(native ? { viewport: null } : { viewport: { width, height }, deviceScaleFactor: scale });
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => /error|warn/.test(message.type()) && errors.push(message.text().slice(0, 300)));
  await page.route("http://house.test/", (route) => route.fulfill({ contentType: "text/html", body: PAGE }));
  await page.goto("http://house.test/");
  await page.addScriptTag({ type: "module", content: card(read("easy-floorplan-card.js")) });
  await page.evaluate(async ([config, states]) => {
    window.calls = [];
    document.addEventListener("hass-more-info", (event) => window.calls.push(`info ${event.detail.entityId}`));
    customElements.define("ha-icon", class extends HTMLElement { connectedCallback() { this.textContent = "●"; } });
    const freeze = (value) => {
      if (value && typeof value === "object") Object.values(Object.freeze(value)).forEach(freeze);
      return value;
    };
    const card = document.querySelector("easy-floorplan-card");
    card.setConfig(freeze(config));
    card.hass = {
      states, entities: {}, config: { latitude: 52.1, longitude: 5.1 },
      formatEntityAttributeValue: ({ attributes }, name) => `${attributes[name]}${{ temperature: " °C", current_temperature: " °C", current_position: "%" }[name] ?? ""}`,
      formatEntityState: ({ state, attributes }) => [state, attributes.unit_of_measurement].filter(Boolean).join(" "),
      callService: async (domain, service, data, target) => { window.calls.push(`call ${domain}.${service} ${JSON.stringify({ ...data, ...target })}`); },
    };
    await card.updateComplete;
  }, [config, states]);
  await page.evaluate(watch);
  await page.addScriptTag({ type: "module", content: read("house-map.js").replace("orbits.set(this, new Orbit(this))", "orbits.set(this, window.orbit = new Orbit(this))") });
  await page.waitForFunction(() => window.orbit?.stopped || window.orbit?.view?.look.dressing.value === 1);
  await page.waitForTimeout(400);
  const settled = () => page.waitForFunction(() => !window.orbit.gliding);
  const button = async (name) => {
    await page.locator("easy-floorplan-card button", { hasText: name }).filter({ visible: true }).first().click();
    await page.waitForTimeout(500);
    await settled();
  };
  return { browser, page, errors, settled, button };
}
