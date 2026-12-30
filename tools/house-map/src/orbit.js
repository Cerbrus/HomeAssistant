import { activity, buildHouse, inside, middleOf, prepare, running, span, storeysOf, wholeOf } from "./house.js";
import { View } from "./view.js";
import { sunAt } from "./sun.js";
import { PLAN_STYLE, PlanStill, drawPlan, indoors } from "./plan.js";
import { CUBE_STYLE, ViewCube, towards } from "./cube.js";

const TAG = "easy-floorplan-card";
const THRESHOLD = 6;
const TURN_PER_WIDTH = 220;
const TILT_PER_HEIGHT = 130;
const START_TILT = 35;
const ZOOM_STEP = 1.5;
const ZOOM_RANGE = [0.3, 10];
const HOLD_MS = 500;
const DOUBLE_MS = 250;
const GESTURES = ["tap", "hold", "double_tap"];
const RAD = Math.PI / 180;
const METHODS = ["_activeFloor", "_areaGestures", "_displayConfig", "_furnitureControl", "_goToFloor", "_onAreaAction", "_onOpeningAction", "_onPanDown", "_onPlanWheel", "_openingPress", "_resetView", "_zoomStep"];
const FIELDS = ["_appearanceOverride", "_viewOverride", "_zoomedAreaId"];
const STYLE = `
:host([fill-page]) ha-card { height: calc(100dvh - var(--header-height, 56px) - var(--safe-area-inset-top, 0px) - var(--safe-area-inset-bottom, 0px)) !important; }
:host([fill-page]) .stage { aspect-ratio: auto !important; flex: 1 1 0 !important; overflow: clip; }
:host(:not([orbit])) .plan.panning .plan-zoom { will-change: transform; }
:host([orbit]) .stage { touch-action: none; cursor: grab; user-select: none; -webkit-user-select: none; }
:host([fill-page]) :is(.stage, .plan, .plan-zoom):focus-visible { outline: none; }
:host([orbit]) .plan { touch-action: none !important; cursor: inherit !important; background: none !important; }
:host([orbit]) .plan.line-art { --fp-line-ink: var(--orbit-ink); --fp-skin-bg: var(--orbit-paper); --card-background-color: var(--orbit-paper); --secondary-text-color: var(--orbit-ink); --fp-skin-badge-bg: var(--orbit-paper); }
:host([orbit]) .line-art .area-label { text-shadow: 0 0 3px var(--orbit-paper), 0 0 3px var(--orbit-paper); }
:host(:not([orbit])) .orbit-style { display: none !important; }
:host([fill-page]) .card-shell { position: relative; }
:host([fill-page]) .stage { --step: 34px; --name: 12px; }
:host([fill-page]) .view-controls { position: absolute; left: 0; bottom: 0; padding: 8px; border: 0; background: none; }
:host([fill-page]) .view-segment { box-shadow: 0 1px 4px rgba(0, 0, 0, 0.3); }
:host([fill-page]) .zoom-out { top: calc(8px - var(--stage-top, 0px)); left: calc(8px - var(--stage-side, 0px)); }
:host([fill-page]) :is(.view-actions, .zoom-steps), :host([orbit]) .floor-switcher { display: none; }
:host([fill-page]) .floor-switcher { position: absolute; right: calc(10px - var(--stage-side, 0px)); bottom: calc(3 * var(--step) + 24px - var(--stage-bottom, 0px)); top: auto; left: auto; z-index: 2; flex-flow: column-reverse; gap: 0; }
:host([fill-page]) .floor-switcher .floor-button { min-height: 30px; padding: 0 4px; border: 0; background: none; box-shadow: none; text-align: right; font: 500 14px sans-serif; color: var(--primary-text-color); opacity: 0.8; }
:host([fill-page]) .floor-switcher .floor-button.active { opacity: 1; font-weight: 700; color: var(--primary-color, #03a9f4); }
:host([fill-page]) .floor-switcher .floor-button:last-child { display: none; }
:host([fill-page]:not([orbit])) .stage { box-sizing: border-box; padding: 8px 8px 64px; }
@container fp-card (max-width: 600px) {
  :host([fill-page]) .stage { --step: 38px; --name: 13px; }
  :host([fill-page]) .view-controls { top: 0; bottom: auto; }
  :host([fill-page]) .zoom-out { top: calc(64px - var(--stage-top, 0px)); }
  :host([fill-page]) .orbit-tools { top: 64px; }
  .orbit-tools .orbit-time { bottom: 0; }
  .orbit-time .panel { width: 210px; }
  :host([fill-page]:not([orbit])) .stage { padding: 64px 8px; }
}
@container fp-card (max-width: 449px) { .orbit-style small { display: none; } }
:host([orbit]) .item > .label { transition: opacity 0.15s; }
:host([orbit]) .item > .label[crowded] { opacity: 0; pointer-events: none; }
.orbit-style small { font: inherit; }
@media (pointer: coarse) and (max-width: 600px), (pointer: coarse) and (max-height: 500px) {
  :host([fill-page]) .plan.scale-plan .items :is(.item, .area-label) { --fp-u: calc(200cqw / var(--fp-plan-w)); }
}
:host([orbit-target]) .stage { cursor: pointer; }
:host([orbit-drag]) .stage { cursor: grabbing; }
:host([orbit]) .plan-zoom { transform: none !important; transition: none !important; }
:host([orbit]) .plan-zoom .items { --fp-inv-zoom: 1 !important; }
:host([orbit]) .plan-zoom svg:not(.items svg) { display: none !important; }
:host([orbit]) .items > * { will-change: translate; }
:host([orbit]) .view-rotation output { contain: strict; height: 1.2em; }
:host([orbit]) .plan-zoom .fp-furniture-link, :host([orbit]) .plan-zoom .shutter-mark { display: none; }
.orbit-canvas, .orbit-keys { position: absolute; display: none; pointer-events: none; }
:host([orbit]) :is(.orbit-canvas, .orbit-keys) { display: block; }
.orbit-keys button { position: absolute; left: -22px; top: -22px; width: 44px; height: 44px; padding: 0; border: 0; border-radius: 8px; background: none; pointer-events: none; }
.orbit-keys button:focus-visible { outline: 3px solid var(--primary-color, #03a9f4); }
.orbit-busy { position: absolute; z-index: 1; left: 50%; top: 50%; width: 44px; height: 44px; margin: -22px; box-sizing: border-box; display: none; pointer-events: none; border-radius: 50%; border: 4px solid color-mix(in srgb, var(--orbit-ink, #28343e) 25%, transparent); border-top-color: var(--primary-color, #03a9f4); filter: drop-shadow(0 0 3px var(--orbit-paper, #fff)); animation: orbit-busy 0.9s linear infinite; transition: opacity 0.2s, visibility 0s; }
:host([orbit]) .orbit-busy { display: block; }
.orbit-busy[done] { opacity: 0; visibility: hidden; animation-play-state: paused; transition: opacity 0.2s, visibility 0s 0.2s; }
@keyframes orbit-busy { to { rotate: 1turn; } }
@media (prefers-reduced-motion: reduce) { .orbit-busy { animation: none; } }
.orbit-tools { position: absolute; z-index: 2; inset: 8px; display: none; pointer-events: none; flex-direction: column; justify-content: flex-end; align-items: flex-end; gap: 14px; color: var(--primary-text-color); --halo: 0 0 3px var(--card-background-color, #fff), 0 0 3px var(--card-background-color, #fff), 0 0 5px var(--card-background-color, #fff); }
:host([fill-page]) .orbit-tools { display: flex; }
:host(:not([orbit])) .orbit-tools :is(.orbit-slice, .orbit-switch, .orbit-time, .view-cube) { display: none; }
.orbit-tools button { pointer-events: auto; cursor: pointer; touch-action: manipulation; color: inherit; }
.orbit-steps { display: flex; flex-direction: column; gap: 4px; }
.orbit-icon { width: var(--step); height: var(--step); display: grid; place-items: center; padding: 0; border: 1px solid var(--divider-color, #ccc); border-radius: 8px; background: var(--card-background-color, #fff); --mdc-icon-size: 20px; }
.orbit-icon.bare { position: absolute; bottom: 0; right: calc(var(--step) + 4px); border: 0; background: none; filter: drop-shadow(0 0 2px var(--card-background-color, #fff)) drop-shadow(0 0 2px var(--card-background-color, #fff)); }
.orbit-icon.bare.left { right: calc(2 * var(--step) + 8px); }
:host([orbit]) .orbit-icon.bare { bottom: calc(2 * var(--step) + 8px); right: calc(var(--step) / 2 + 35px); }
:host([orbit]) .orbit-icon.bare.left { right: calc(var(--step) / 2 + 109px); }
.orbit-tools button:focus-visible { outline: 2px solid var(--primary-color, #03a9f4); outline-offset: 1px; }
.orbit-switch { height: 20px; display: flex; align-items: center; gap: 8px; padding: 0; border: 0; background: none; font: 500 var(--name) sans-serif; text-shadow: var(--halo); }
.orbit-switch i { position: relative; width: 34px; height: 20px; border-radius: 10px; background: var(--disabled-text-color, #777); transition: background 0.15s; }
.orbit-switch i::after { content: ""; position: absolute; top: 2px; left: 2px; width: 16px; height: 16px; border-radius: 50%; background: #fff; transition: translate 0.15s; }
.orbit-switch[aria-checked="true"] i { background: color-mix(in srgb, var(--primary-color, #03a9f4) 80%, #000); }
.orbit-switch[aria-checked="true"] i::after { translate: 14px; }
.orbit-switch:disabled { opacity: 0.4; cursor: default; }
.orbit-tools:not([solid]) .orbit-walls, .orbit-tools:not([shaded]) :is(.orbit-light, .orbit-time), .orbit-tools:not([bright]) .orbit-time { display: none; }
.orbit-time { position: absolute; left: 0; bottom: 58px; display: flex; flex-direction: column; align-items: flex-start; gap: 6px; font: 500 var(--name) sans-serif; }
.orbit-time :is(.chip, .panel) { border: 1px solid var(--divider-color, #ccc); border-radius: 8px; background: var(--card-background-color, #fff); box-shadow: 0 1px 4px rgba(0, 0, 0, 0.3); }
.orbit-time .chip { height: var(--step); display: flex; align-items: center; gap: 6px; padding: 0 12px 0 8px; font: inherit; --mdc-icon-size: 20px; }
.orbit-time .chip[aria-expanded="true"] { border-color: var(--primary-color, #03a9f4); }
.orbit-time .panel { width: 250px; box-sizing: border-box; padding: 10px 12px; display: grid; gap: 8px; pointer-events: auto; cursor: default; }
.orbit-time .panel[hidden] { display: none; }
.orbit-time label { display: grid; grid-template-columns: 1fr auto; gap: 2px; }
.orbit-time output { font-weight: 700; }
.orbit-time input { grid-column: 1 / -1; width: 100%; height: 24px; margin: 0; accent-color: var(--primary-color, #03a9f4); cursor: pointer; }
.orbit-time .now { justify-self: end; min-height: 28px; padding: 0 4px; border: 0; background: none; font: inherit; color: var(--primary-color, #03a9f4); }
.orbit-time .now:disabled { opacity: 0.4; cursor: default; }
.orbit-slice { position: relative; flex: 0 1 364px; min-height: 0; width: var(--step); pointer-events: auto; cursor: ns-resize; touch-action: none; }
.orbit-slice .scale { position: absolute; inset: 12px 0; }
.orbit-slice :is(.rail, .kept) { position: absolute; left: calc(50% - 3px); bottom: 0; width: 6px; border-radius: 3px; }
.orbit-slice .rail { top: 0; box-sizing: border-box; background: var(--card-background-color, #fff); border: 1px solid var(--divider-color, #ccc); box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2); }
.orbit-slice .kept { top: var(--cut); background: var(--primary-color, #03a9f4); }
.orbit-slice .knob { position: absolute; top: var(--cut); left: 50%; width: 22px; height: 22px; margin: -11px; box-sizing: border-box; border-radius: 50%; background: var(--primary-color, #03a9f4); border: 3px solid var(--card-background-color, #fff); box-shadow: 0 1px 4px rgba(0, 0, 0, 0.5); }
.orbit-slice .mark { position: absolute; right: calc(50% - 9px); height: 26px; padding: 0 0 0 12px; border: 0; background: none; transform: translateY(-50%); display: flex; align-items: center; gap: 6px; font: 500 var(--name) sans-serif; white-space: nowrap; text-shadow: var(--halo); opacity: 0.8; }
.orbit-slice .mark::after { content: ""; width: 18px; height: 2px; border-radius: 1px; background: var(--primary-text-color); }
.orbit-slice .mark:is(:hover, :focus-visible, [aria-current="true"]) { opacity: 1; color: var(--primary-color, #03a9f4); }
.orbit-slice .mark[aria-current="true"] { font-weight: 700; }
${CUBE_STYLE}
${PLAN_STYLE}`;
const SLICE_MS = 450;
const SLICE_KEYS = { ArrowUp: -0.02, ArrowDown: 0.02, PageUp: -0.1, PageDown: 0.1, Home: -1, End: 1 };
const MOST_HIDDEN = 0.99;
const NARROW = 600;
const SLICE_ROOM = 46;
const ICON = (name, icon, label) => `<button type="button" class="orbit-icon ${name}" aria-label="${label}" title="${label}"><ha-icon icon="mdi:${icon}"></ha-icon></button>`;
const TOOLS = `
<div class="orbit-slice"><div class="scale"><i class="rail"></i><i class="kept"></i><span class="marks"></span><i class="knob" role="slider" tabindex="0" aria-label="Hide the top of the house" aria-orientation="vertical" aria-valuemin="0" aria-valuemax="99"></i></div></div>
<button type="button" class="orbit-switch orbit-walls" role="switch">Lower walls<i></i></button>
<button type="button" class="orbit-switch orbit-light" role="switch">Lighting<i></i></button>
<button type="button" class="orbit-switch orbit-doors" role="switch">Open doors<i></i></button>
<div class="orbit-steps">${ICON("in", "plus", "Zoom in")}${ICON("out", "minus", "Zoom out")}${ICON("home", "home-outline", "Reset view")}</div>
${ICON("bare left", "restore", "Rotate left")}${ICON("bare right", "reload", "Rotate right")}
<div class="orbit-time">
<div class="panel" hidden>
<label>Time<output class="hour"></output><input class="minutes" type="range" min="0" max="1435" step="5"></label>
<label>Day<output class="date"></output><input class="day" type="range" min="1" max="365"></label>
<button type="button" class="now">Back to now</button>
</div>
<button type="button" class="chip" aria-expanded="false" title="Light at another time"><ha-icon></ha-icon><span></span></button>
</div>`;
const MINUTE_MS = 60000;
const SEGMENTS = ["abcdef", "bc", "abged", "abgcd", "fgbc", "afgcd", "afgedc", "abc", "abcdefg", "abcdfg"].map((lit) => [...lit].reduce((sum, name) => sum + (1 << "abcdefg".indexOf(name)), 0));
const HOUR = { hour: "2-digit", minute: "2-digit" };
const DATE = { day: "numeric", month: "short" };
const written = (moment, parts) => moment.toLocaleString("en-GB", parts);
const dayOf = (moment) => Math.round((new Date(moment.getFullYear(), moment.getMonth(), moment.getDate()) - new Date(moment.getFullYear(), 0, 1)) / 86400000) + 1;
const ATTIC_CUT = 64;
const STOREY_CUT = 24;

const START_STYLE = "solid";
const ROOM_NAME_HEIGHT = 200;
const EXTRA_STYLES = { solid: ["Solid", ""], wireframe: ["Wire", "frame"] };
const rename = (button, name) => {
  if (button.textContent !== name) button.textContent = name;
};

const shaped = (config) => !!config?.action && config.action !== "none";

const within = (value, low, high) => Math.max(low, Math.min(high, value));

const missing = (card) => [
  ...METHODS.filter((name) => typeof card[name] !== "function"),
  ...FIELDS.filter((name) => !(name in card)),
  ...(typeof card._rotation?.turn === "function" ? [] : ["_rotation.turn"]),
];

class Orbit {
  constructor(card) {
    this.card = card;
    const gone = missing(card);
    if (gone.length) this.stop(`Easy Floorplan no longer has ${gone.join(", ")}`);
    else this.attach();
  }

  attach() {
    const { card } = this;
    this.pointers = new Map();
    this.still = new PlanStill((zoom) => card._onZoomSettled({ target: zoom, currentTarget: zoom }));
    this.camera = { turn: 0, tilt: START_TILT, zoom: 1 };
    const root = card.shadowRoot;
    root.append(Object.assign(document.createElement("style"), { textContent: STYLE }));
    this.canvas = Object.assign(document.createElement("canvas"), { className: "orbit-canvas" });
    this.cube = new ViewCube({
      look: (...view) => this.face(...view),
      spin: (turn, tilt) => {
        if (this.gliding) this.halt();
        this.camera.turn += turn;
        this.camera.tilt = within(this.camera.tilt + tilt, 0, 90);
        this.schedule();
      },
      settle: () => this.remember(),
    });
    this.tools = Object.assign(document.createElement("div"), { className: "orbit-tools", innerHTML: TOOLS });
    const press = (name, action) => this.tools.querySelector(name).addEventListener("click", action);
    press(".in", () => card._zoomStep(1));
    press(".out", () => card._zoomStep(-1));
    press(".home", () => card._resetView());
    press(".left", () => card._rotation.turn(-90));
    press(".right", () => card._rotation.turn(90));
    press(".orbit-walls", () => this.lowerWalls(!this.lower));
    press(".orbit-light", () => this.lightUp(!this.bright));
    press(".orbit-doors", () => this.openDoors(this.doors.size ? [] : this.scene.doors.map(({ id }) => id)));
    press(".now", () => this.travel());
    press(".chip", () => {
      this.time.panel.hidden = !this.time.panel.hidden;
      this.time.chip.setAttribute("aria-expanded", !this.time.panel.hidden);
      this.showTime();
    });
    this.tools.append(this.cube.el);
    this.slicer = this.tools.querySelector(".orbit-slice");
    this.knob = this.slicer.querySelector(".knob");
    this.scale = this.slicer.querySelector(".scale");
    this.walls = this.tools.querySelector(".orbit-walls");
    this.slicer.addEventListener("click", ({ target }) => target.dataset.share && this.slideTo(Number(target.dataset.share)));
    this.slicer.addEventListener("pointerdown", (ev) => {
      if (ev.target.dataset.share) return;
      this.slicer.setPointerCapture(ev.pointerId);
      this.slicer.toggleAttribute("held", true);
      this.sliceAt(ev);
    });
    this.slicer.addEventListener("pointermove", (ev) => this.slicer.hasAttribute("held") && this.sliceAt(ev));
    for (const type of ["pointerup", "pointercancel"]) this.slicer.addEventListener(type, () => this.slicer.removeAttribute("held"));
    this.knob.addEventListener("keydown", (ev) => {
      const step = SLICE_KEYS[ev.key];
      if (!step) return;
      ev.preventDefault();
      this.slideTo(this.hidden + step, 0);
    });
    this.time = Object.fromEntries(["panel", "chip", "hour", "date", "minutes", "day", "now"].map((name) => [name, this.tools.querySelector(`.orbit-time .${name}`)]));
    for (const input of [this.time.minutes, this.time.day]) input.addEventListener("input", () => this.travel(new Date(new Date().getFullYear(), 0, input === this.time.day ? input.value : dayOf(this.moment), 0, this.time.minutes.value)));
    this.lowerWalls(localStorage.getItem(this.wallsKey) !== "off");
    this.lightUp(localStorage.getItem(this.lightKey) !== "off");
    this.openDoors(this.savedDoors);
    this.busy = Object.assign(document.createElement("div"), { className: "orbit-busy", role: "status", ariaLabel: "Loading the textures" });
    this.busy.toggleAttribute("done", true);
    this.keys = Object.assign(document.createElement("div"), { className: "orbit-keys" });
    for (const type of ["mousedown", "pointerdown", "pointermove", "pointerup", "pointercancel", "click", "keydown"]) {
      root.addEventListener(type, (ev) => this[type](ev), true);
    }
    root.addEventListener("wheel", (ev) => this.wheel(ev), { capture: true, passive: false });
    this.card.addEventListener("pointerleave", () => this.view?.swinging.hover() && this.schedule());
    this.canvas.addEventListener("webglcontextrestored", () => this.schedule());
    this.buttons = Object.entries(EXTRA_STYLES).map(([style, [short, rest]]) => {
      const button = Object.assign(document.createElement("button"), { type: "button", className: "orbit-style", ariaLabel: short + rest, innerHTML: `<span>${short}<small>${rest}</small></span>` });
      button.addEventListener("click", () => this.choose(style));
      return { style, button };
    });
    this.choose(localStorage.getItem(this.styleKey) ?? START_STYLE);
    this.resize = new ResizeObserver(() => {
      this.frameStage();
      this.measure();
      this.schedule();
    });
    const instead = (owner, name, mine) => {
      const original = owner[name];
      owner[name] = (...args) => (this.on ? mine(original, args) : original.apply(owner, args));
    };
    const strip = (plan) => ({ ...plan, walls: [], openings: [], furniture: [] });
    const display = card._displayConfig;
    card._displayConfig = () => {
      const config = display.call(card);
      const shown = this.on ? strip : indoors;
      return { ...shown(config), ...(config.floors && { floors: config.floors.map(shown) }) };
    };
    instead(card, "_onPanDown", () => {});
    instead(card, "_onPlanWheel", () => {});
    instead(card, "_zoomStep", (_, [step]) => this.zoomTo(this.goal.zoom * ZOOM_STEP ** step));
    instead(card, "_resetView", (original) => {
      original.call(card);
      this.choose(START_STYLE);
      this.lowerWalls(true);
      this.openDoors([]);
      this.travel();
      this.slideTo(this.stopOf(this.floor));
      this.room = undefined;
      this.before = undefined;
      this.glide({ ...this.home(), turn: Math.round(this.camera.turn / 360) * 360, tilt: START_TILT });
      this.remember();
    });
    instead(card._rotation, "turn", (_, [step]) => {
      const { turn } = this.goal;
      this.glide({ turn: (step > 0 ? Math.floor(turn / 90 + 1e-6) + 1 : Math.ceil(turn / 90 - 1e-6) - 1) * 90 });
      this.remember();
    });
  }

  stop(reason) {
    const { card } = this;
    this.stopped = true;
    console.warn(`House map: 3D renderer switched off, the card's own view is used. ${reason}`);
    this.unfinished?.cancel();
    if (this.canvas) {
      this.ownButtons.forEach((button, i) => rename(button, ["Normal", "Line art"][i]));
      this.halt();
      cancelAnimationFrame(this.frame);
      this.resize?.disconnect();
      for (const { el } of this.anchors ?? []) Object.assign(el.style, { translate: "", visibility: "" });
      for (const el of [this.canvas, this.keys, this.busy, this.tools, ...(this.buttons ?? []).map(({ button }) => button)]) el?.remove();
    }
    for (const name of ["orbit", "fill-page", "orbit-target", "orbit-drag"]) card.removeAttribute(name);
    card.requestUpdate();
  }

  get on() {
    const { card } = this;
    return !this.stopped && card._config?.freeRotation === true && (card._viewOverride ?? card._config.view) === "3d" && this.start();
  }

  get styleKey() {
    return `house-map-style:${location.pathname}`;
  }

  get wallsKey() {
    return `house-map-walls:${location.pathname}`;
  }

  lowerWalls(lower) {
    this.lower = lower;
    this.walls.setAttribute("aria-checked", lower);
    localStorage.setItem(this.wallsKey, lower ? "on" : "off");
    if (this.scene) this.schedule();
  }

  get lightKey() {
    return `house-map-light:${location.pathname}`;
  }

  lightUp(bright) {
    this.bright = bright;
    this.tools.querySelector(".orbit-light").setAttribute("aria-checked", bright);
    this.tools.toggleAttribute("bright", bright);
    localStorage.setItem(this.lightKey, bright ? "on" : "off");
    if (this.scene) this.schedule();
  }

  get doorsKey() {
    return `house-map-doors:${location.pathname}`;
  }

  get savedDoors() {
    try {
      return JSON.parse(localStorage.getItem(this.doorsKey)) ?? [];
    } catch {
      return [];
    }
  }

  openDoors(doors) {
    this.doors = new Set(doors);
    this.tools.querySelector(".orbit-doors").setAttribute("aria-checked", this.doors.size !== 0);
    localStorage.setItem(this.doorsKey, JSON.stringify([...this.doors]));
    if (!this.scene) return;
    this.view.swinging.wanted = this.doors;
    this.schedule();
  }

  toggleDoor(id) {
    this.openDoors(this.doors.has(id) ? [...this.doors].filter((open) => open !== id) : [...this.doors, id]);
  }

  get moment() {
    return this.preview ?? new Date();
  }

  travel(moment) {
    this.preview = moment;
    this.schedule();
  }

  showTime(sun) {
    const { moment, preview, time } = this;
    const [hour, date] = [HOUR, DATE].map((parts) => written(moment, parts));
    time.chip.querySelector("span").textContent = preview ? `${date}, ${hour}` : "Now";
    if (sun) time.chip.querySelector("ha-icon").icon = `mdi:${sun.elevation > 0 ? "white-balance-sunny" : "weather-night"}`;
    if (time.panel.hidden) return;
    time.now.disabled = !preview;
    Object.assign(time.hour, { textContent: hour });
    Object.assign(time.date, { textContent: date });
    time.minutes.value = moment.getHours() * 60 + moment.getMinutes();
    time.day.value = dayOf(moment);
  }

  get light() {
    const { bright, moment, preview, card: { hass }, config: { lighting }, scene: { lamps } } = this;
    const { latitude, longitude } = hass?.config ?? {};
    if (!bright || !lighting || !Number.isFinite(latitude)) return undefined;
    const sun = sunAt(moment, latitude, longitude);
    const evening = sun.elevation < 0 && moment.getHours() >= 12;
    const lit = new Set(lamps.keys().filter((i) => (lamps[i].entity ? running(hass.states[lamps[i].entity]) : evening)));
    return { sun, lit, front: lighting.front, clouds: preview ? 0 : (hass.states[lighting.clouds]?.attributes.cloud_coverage ?? 0) / 100 };
  }

  get style() {
    const { card } = this;
    if ((card._appearanceOverride ?? card._config.appearance) === "line-art") return "line-art";
    return this.extra ?? "normal";
  }

  choose(style) {
    const appearance = style === "line-art" ? style : "normal";
    this.extra = style in EXTRA_STYLES ? style : undefined;
    this.card._appearanceOverride = appearance === (this.card._config.appearance ?? "normal") ? undefined : appearance;
    this.card.requestUpdate();
  }

  get ownButtons() {
    return this.card.shadowRoot.querySelectorAll('.view-segment[aria-label="Appearance"] button:not(.orbit-style)');
  }

  offer() {
    const [plain, lineArt] = this.ownButtons;
    if (!plain) return;
    rename(plain, this.on ? "Transparent" : "Normal");
    rename(lineArt, "Outline");
    const [solid, wireframe] = this.buttons.map(({ button }) => button);
    if (lineArt.nextSibling !== wireframe) {
      plain.addEventListener("click", () => this.choose("normal"));
      plain.before(solid);
      lineArt.after(wireframe);
    }
    const { style } = this;
    for (const { button, style: own } of this.buttons) button.setAttribute("aria-pressed", style === own);
    plain.setAttribute("aria-pressed", style === "normal" || (style in EXTRA_STYLES && !this.on));
    if (style !== (localStorage.getItem(this.styleKey) ?? START_STYLE)) localStorage.setItem(this.styleKey, style);
  }

  get goal() {
    return { ...this.camera, ...this.gliding?.to };
  }

  get memory() {
    return `house-map-view:${location.pathname}:${this.floor.id}`;
  }

  get depths() {
    const { tall } = this.scene;
    return [-tall, 2 * tall];
  }

  home() {
    return { zoom: 1, target: [...middleOf(this.config, this.floor), (this.base + this.top) / 2] };
  }

  remember() {
    const { turn, tilt, zoom, target: [x, y, z] } = { ...this.goal, ...this.before };
    localStorage.setItem(this.memory, JSON.stringify({ turn: turn % 360, tilt, zoom, target: [x, y, z - this.base] }));
  }

  recall() {
    let saved = {};
    try {
      saved = JSON.parse(localStorage.getItem(this.memory)) ?? {};
    } catch {}
    const { zoom, target } = this.home();
    const number = (value, fallback, low, high) => within(Number.isFinite(value) ? value : fallback, low, high);
    const [x0, x1, y0, y1] = this.scene.box;
    const limits = [[x0, x1], [y0, y1], this.depths];
    return {
      turn: number(saved.turn, 0, -360, 360),
      tilt: number(saved.tilt, START_TILT, 0, 90),
      zoom: number(saved.zoom, zoom, ...ZOOM_RANGE),
      target: limits.map((limit, i) => number(saved.target?.[i] + [0, 0, this.base][i], target[i], ...limit)),
    };
  }

  start() {
    if (this.view) return true;
    if (this.failed) return false;
    try {
      this.view = new View(this.canvas, () => this.schedule());
    } catch {
      this.failed = true;
    }
    return !this.failed;
  }

  sync() {
    const { card } = this;
    const zoom = card.shadowRoot.querySelector(".plan-zoom");
    const on = !!zoom && this.on;
    card.toggleAttribute("orbit", on);
    card.toggleAttribute("fill-page", card._config.freeRotation === true);
    this.offer();
    this.watch(zoom);
    const stage = zoom?.closest(".stage");
    if (stage && this.tools.parentNode !== stage) stage.append(this.tools);
    this.tools.toggleAttribute("solid", this.style === "solid");
    this.tools.toggleAttribute("shaded", ["solid", "normal"].includes(this.style));
    const floor = card._activeFloor(card._config);
    if (!on && floor.whole) {
      this.resting = storeysOf(card._config).at(-1).id;
      card._goToFloor(card._config.floors, this.resting);
    }
    if (!on) {
      if (card.hasAttribute("fill-page")) {
        drawPlan(card.shadowRoot, floor, this.style === "line-art");
        this.still.watch(zoom);
      }
      if (!this.anchors) return;
      this.camera = this.goal;
      this.halt();
      for (const { el } of this.anchors) Object.assign(el.style, { translate: "", visibility: "" });
      this.anchors = undefined;
      return;
    }
    if (this.canvas.parentNode !== zoom) {
      zoom.prepend(this.canvas, this.keys);
    }
    const plan = zoom.closest(".plan");
    if (this.busy.parentNode !== plan) plan.append(this.busy);
    const states = card.hass?.states ?? {};
    const watched = card._config.floors.flatMap((f) => [...(f.furniture ?? []).map((piece) => piece.entity), ...(f.openings ?? []).map((o) => o.shutterEntity)]).filter(Boolean);
    const key = JSON.stringify([...new Set(watched)].map((id) => [id, activity(states[id]), states[id]?.attributes.current_position]));
    if (key !== this.key || card._config !== this.config) {
      const changed = card._config !== this.config;
      if (changed) this.revision = (this.revision ?? 0) + 1;
      this.key = key;
      this.config = card._config;
      if (changed) {
        this.unfinished?.cancel();
        const at = storeysOf(card._config).findIndex(({ id }) => id === floor.id);
        this.unfinished = { highest: at < 0 ? Infinity : at, enclosed: this.style !== "solid", cancel: prepare(card._config, states, () => this.complete()) };
      }
      this.build();
      if (changed) {
        this.markSlice();
        this.floor &&= card._config.floors.find(({ id }) => id === this.floor.id);
      }
      if (this.floor) this.label();
    }
    if (this.style !== "solid" && this.unfinished?.enclosed === false) this.complete();
    this.measure();
    const { resting } = this;
    this.resting = undefined;
    if (this.floor && resting === floor.id) card._goToFloor(card._config.floors, this.floor.id);
    else if (floor.id !== this.floor?.id) {
      this.hide(this.stopOf(floor));
      this.enter(floor);
      this.measure();
    }
    this.follow();
    this.draw();
  }

  build() {
    const states = this.card.hass?.states ?? {};
    const shutters = this.config.floors.flatMap(({ openings = [] }) => openings).map(({ shutterEntity }) => [states[shutterEntity]?.state, states[shutterEntity]?.attributes.current_position]);
    this.scene = { ...buildHouse(this.config, states, this.unfinished), partial: this.unfinished !== undefined, shape: JSON.stringify([this.revision, shutters, this.unfinished === undefined]) };
    this.view.swinging.wanted = this.doors;
    this.view.load(this.scene);
  }

  complete() {
    if (!this.unfinished) return;
    this.unfinished.cancel();
    this.unfinished = undefined;
    this.build();
    this.schedule();
  }

  get base() {
    return this.floor.base ?? 0;
  }

  get top() {
    return (1 - this.stopOf(this.floor)) * this.scene.tall;
  }

  get centred() {
    const { zoom, target } = this.goal;
    const home = this.home();
    return Math.abs(zoom - home.zoom) < 0.01 && target.every((v, i) => Math.abs(v - home.target[i]) < 1);
  }

  enter(floor, centring = true) {
    const { card } = this;
    const from = this.floor;
    if (from) this.complete();
    const fit = from && this.fit;
    const { turn, tilt, zoom, target } = { ...this.goal, ...this.before };
    this.floor = floor;
    this.room = undefined;
    this.before = undefined;
    this.halt();
    this.label();
    for (const mark of this.slicer.querySelectorAll(".mark")) mark.setAttribute("aria-current", mark.dataset.floor === floor.id);
    this.walls.disabled = floor.whole === true;
    if (from) {
      this.camera = { turn, tilt, zoom: (zoom * fit) / this.fit, target };
      if (centring) this.glide({ zoom, target: this.home().target });
    } else this.camera = this.recall();
    if (card._activeFloor(card._config).id !== floor.id) card._goToFloor(card._config.floors, floor.id);
  }

  face(x, y, z) {
    const { heading, tilt } = towards(x, y, z);
    const offset = (this.card._config.rotation ?? 0) + 45;
    const now = this.camera.turn;
    const wanted = heading === undefined ? Math.round((now + offset) / 90) * 90 - offset : heading - offset;
    this.halt();
    this.pivot();
    this.glide({ turn: now + ((((wanted - now + 180) % 360) + 360) % 360) - 180, tilt, target: this.camera.target });
    this.remember();
  }

  sliceAt(ev) {
    const { top, height } = this.scale.getBoundingClientRect();
    this.slideTo((ev.clientY - top) / height, 0);
  }

  slideTo(wanted, time = SLICE_MS) {
    cancelAnimationFrame(this.sliding);
    const share = within(wanted, 0, MOST_HIDDEN);
    const from = this.hidden;
    const floor = this.standing(share);
    if (floor.id !== this.floor.id) this.enter(floor, time || this.centred);
    else if (time) this.glide(this.home());
    const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const began = performance.now();
    const step = () => {
      const t = time && !still ? Math.min(1, (performance.now() - began) / time) : 1;
      this.hide(from + (share - from) * (1 - (1 - t) ** 3));
      if (t < 1) this.sliding = requestAnimationFrame(step);
    };
    step();
  }

  standing(share) {
    if (!share) return wholeOf(this.config);
    return storeysOf(this.config).findLast(({ base }) => base < (1 - share) * this.scene.tall);
  }

  hide(share) {
    this.hidden = share;
    const percent = Math.round(share * 100);
    this.slicer.style.setProperty("--cut", `${share * 100}%`);
    this.knob.setAttribute("aria-valuenow", percent);
    this.knob.setAttribute("aria-valuetext", `${percent}% hidden, ${this.standing(share).name}`);
    this.schedule();
  }

  stopOf(floor) {
    if (floor.whole) return 0;
    const above = this.config.floors.find(({ base }) => base > floor.base);
    return 1 - (above ? above.base - STOREY_CUT : floor.base + ATTIC_CUT) / this.scene.tall;
  }

  markSlice() {
    this.slicer.querySelector(".marks").replaceChildren(...this.config.floors.map((floor) => {
      const share = this.stopOf(floor);
      const mark = Object.assign(document.createElement("button"), { type: "button", className: "mark", textContent: floor.short ?? floor.name });
      Object.assign(mark.dataset, { share, floor: floor.id });
      mark.style.top = `${share * 100}%`;
      return mark;
    }));
  }

  follow() {
    const id = this.card._zoomedAreaId;
    if (id === this.room) return;
    const area = (this.floor.areas ?? []).find((a) => a.id === id);
    if (area) {
      this.before ??= { zoom: this.goal.zoom, target: this.goal.target };
      const centre = middle(area.points);
      const radius = Math.max(...area.points.map((p) => Math.hypot(p.x - centre[0], p.y - centre[1]))) + 30;
      this.glide({ zoom: within(Math.min(...this.size) / (2 * radius) / this.fit, ...ZOOM_RANGE), target: [...centre, this.base + this.config.wallHeight / 4] });
    } else if (this.before) {
      this.glide(this.before);
      this.before = undefined;
    }
    this.room = id;
  }

  label() {
    const { card, floor } = this;
    const names = card.hass?.states ?? {};
    const name = (id) => names[id]?.attributes.friendly_name ?? id;
    const targets = [
      ...(floor.openings ?? []).map((ref) => ({ kind: "opening", ref, at: [ref.x, ref.y, this.base + Object.values(span(ref, this.config.wallHeight)).reduce((a, b) => a + b) / 2], name: name(ref.entity ?? ref.shutterEntity) ?? ref.type })),
      ...(floor.furniture ?? []).map((ref) => ({ kind: "furniture", ref, at: [ref.x, ref.y, this.base + (ref.elevation?.from ?? 0) + (ref.height3d ?? 0) / 2] })),
      ...(floor.areas ?? []).filter((a) => GESTURES.some((g) => shaped(a[`${g}_action`]))).map((ref) => ({ kind: "area", ref, at: [...middle(ref.points), this.base], name: ref.name })),
    ];
    this.stops = targets.flatMap((target) => {
      const control = this.control(target);
      if (!control) return [];
      const el = Object.assign(document.createElement("button"), { type: "button" });
      el.setAttribute("aria-label", target.name ?? control.name ?? target.ref.id);
      el.addEventListener("click", () => control.run("tap"));
      return [{ el, at: target.at, x: 0, y: 0 }];
    });
    this.keys.replaceChildren(...this.stops.map(({ el }) => el));
  }

  control({ kind, ref }) {
    const { card } = this;
    if (kind === "opening") {
      const press = Object.fromEntries(GESTURES.map((g) => [g, shaped(card._openingPress(ref, g)?.config)]));
      if (!GESTURES.some((g) => press[g])) return undefined;
      return { hold: press.hold, twice: press.double_tap, run: (action) => card._onOpeningAction({ detail: { action } }, ref) };
    }
    if (kind === "furniture") {
      const control = card._furnitureControl(ref, card._config, card._config.floors ?? [this.floor], this.floor.id);
      return control && { hold: control.hasHold, twice: control.hasDoubleClick, name: control.name, run: (action) => control.onAction({ detail: { action } }) };
    }
    const { hasHold, hasDoubleClick } = card._areaGestures(ref);
    return { hold: hasHold, twice: hasDoubleClick, run: (action) => card._onAreaAction({ detail: { action } }, ref) };
  }

  watch(zoom) {
    if (!zoom || zoom === this.watched) return;
    this.watched = zoom;
    this.resize.disconnect();
    this.resize.observe(zoom);
    this.resize.observe(zoom.closest(".stage"));
  }

  frameStage() {
    const plan = this.watched.closest(".plan");
    const { style } = this.card;
    style.setProperty("--stage-side", `${plan.offsetLeft}px`);
    style.setProperty("--stage-top", `${plan.offsetTop}px`);
    style.setProperty("--stage-bottom", `${plan.parentNode.clientHeight - plan.offsetTop - plan.offsetHeight}px`);
  }

  measure() {
    if (!this.floor || !this.card.hasAttribute("orbit")) return;
    const root = this.card.shadowRoot;
    const plan = this.canvas.parentNode.getBoundingClientRect();
    const stage = root.querySelector(".stage").getBoundingClientRect();
    this.offset = [stage.left - plan.left, stage.top - plan.top];
    this.size = [stage.width, stage.height];
    const page = getComputedStyle(this.card);
    const backdrop = getComputedStyle(root.querySelector("ha-card")).backgroundColor;
    this.paper = /^(transparent|rgba\(.*, 0\))$/.test(backdrop) ? page.getPropertyValue("--primary-background-color").trim() || "#fff" : backdrop;
    this.ink = page.getPropertyValue("--primary-text-color").trim() || "#28343e";
    this.card.style.setProperty("--orbit-paper", this.paper);
    this.card.style.setProperty("--orbit-ink", this.ink);
    const box = { left: `${this.offset[0]}px`, top: `${this.offset[1]}px`, width: `${stage.width}px`, height: `${stage.height}px` };
    Object.assign(this.canvas.style, box);
    const items = new Map((this.floor.items ?? []).map((i) => [i.id, [i.x, i.y, this.base + (i.elevation?.from ?? 0)]]));
    const facing = new Map((this.floor.items ?? []).map((i) => [i.id, i.facing]));
    const named = new Set((this.floor.items ?? []).filter((i) => i.showName && !i.readings).map((i) => i.id));
    const texts = new Map((this.floor.texts ?? []).map((t) => [t.id, [t.x, t.y, this.base]]));
    const areas = [...(this.floor.areas ?? [])];
    const areaOf = (el) => {
      const at = areas.findIndex((a) => a.name === el.textContent.trim());
      if (at < 0) return undefined;
      const [{ points, nameHeight = ROOM_NAME_HEIGHT }] = areas.splice(at, 1);
      return [...middle(points), this.base + nameHeight];
    };
    const from = (value, size, offset) => (value.endsWith("%") ? (parseFloat(value) / 100) * size : offset());
    this.anchors = [
      ...[...root.querySelectorAll(".items .item[data-id]")].map((el) => [el, items.get(el.dataset.id)]),
      ...[...root.querySelectorAll(".items .text[data-id]")].map((el) => [el, texts.get(el.dataset.id)]),
      ...[...root.querySelectorAll(".items .area-label")].map((el) => [el, areaOf(el)]),
    ].filter(([, at]) => at).map(([el, at]) => ({
      el, at, facing: facing.get(el.dataset.id), named: named.has(el.dataset.id), x: from(el.style.left, plan.width, () => el.offsetLeft), y: from(el.style.top, plan.height, () => el.offsetTop),
    }));
  }

  schedule() {
    this.frame ||= requestAnimationFrame(() => {
      this.frame = 0;
      if (this.on && this.scene) this.draw();
    });
  }

  get inset() {
    return this.size[0] <= NARROW ? SLICE_ROOM : 0;
  }

  get fit() {
    const { radius } = this.scene;
    const [w, h] = this.size;
    const tall = this.top;
    return Math.min((w - this.inset) / (2 * radius), h / (2 * (radius * Math.sin(START_TILT * RAD) + (tall / 2) * Math.cos(START_TILT * RAD) + 6)));
  }

  axes({ turn, tilt } = this.camera) {
    const angle = ((this.card._config.rotation ?? 0) + 45 + turn) * RAD;
    const [c, s, up, flat] = [Math.cos(angle), Math.sin(angle), Math.sin(tilt * RAD), Math.cos(tilt * RAD)];
    return { c, s, up, flat, right: [c, -s, 0], down: [s * up, c * up, -flat], ray: [s * flat, c * flat, up] };
  }

  aim() {
    this.view.aim(this.axes(), this.camera.target, this.fit * this.camera.zoom, this.size, this.inset);
  }

  get cut() {
    return this.hidden ? (1 - this.hidden) * this.scene.tall : 1e6;
  }

  seen({ facing }) {
    const { ray } = this.view;
    return this.standing(this.hidden).id === this.floor.id && (!facing || facing[0] * ray[0] + facing[1] * ray[1] > 0);
  }

  spot([x, y, z]) {
    return this.view.project([x, y, Math.min(z, this.cut)]);
  }

  declutter() {
    const markers = this.anchors
      .filter((anchor) => anchor.el.matches(".item") && this.seen(anchor))
      .map(({ el, at, named }) => {
        const [x, y] = this.spot(at);
        const half = el.offsetWidth / 2;
        const label = el.querySelector(":scope > .label");
        const start = x - half + (label?.offsetLeft ?? 0);
        const tall = (label?.offsetHeight ?? 0) / 2;
        return { named, label, badge: [x - half, y - half, x + half, y + half], box: [start, y - tall, start + (label?.offsetWidth ?? 0), y + tall] };
      });
    const rooms = this.anchors.filter(({ el }) => el.matches(".area-label")).map(({ el, at }) => {
      const [x, y] = this.spot(at);
      const [wide, tall] = [el.offsetWidth / 2, el.offsetHeight / 2];
      return [x - wide, y - tall, x + wide, y + tall];
    });
    const taken = markers.map(({ badge }) => badge);
    for (const { named, label, badge, box } of markers.filter((marker) => marker.label).sort((a, b) => a.named - b.named)) {
      const free = ![...taken, ...(named ? rooms : [])].some((other) => other !== badge && box[0] < other[2] && other[0] < box[2] && box[1] < other[3] && other[1] < box[3]);
      label.toggleAttribute("crowded", !free);
      if (free) taken.push(box);
    }
  }

  draw() {
    const { view, offset, paper, ink, style } = this;
    if (!this.size?.every(Boolean)) return;
    this.aim();
    view.stand({ cut: this.cut, storey: storeysOf(this.config).indexOf(this.standing(this.hidden)), lower: this.lower });
    this.cube.draw(this.axes());
    const { light } = this;
    if (light) this.showTime(light.sun);
    view.look.clock.value = [this.moment.getHours(), this.moment.getMinutes()].flatMap((part) => [SEGMENTS[Math.floor(part / 10)], SEGMENTS[part % 10]]);
    view.sightings.clear();
    if (view.draw({ style, paper, ink, light })) this.schedule();
    clearTimeout(this.ticking);
    if (!this.preview) this.ticking = setTimeout(() => this.card.isConnected && this.schedule(), MINUTE_MS - (Date.now() % MINUTE_MS));
    this.busy.toggleAttribute("done", !view.stalling);
    this.declutter();
    for (const anchor of [...this.anchors, ...this.stops]) {
      const { el, at, x, y } = anchor;
      el.style.visibility = this.seen(anchor) ? "" : "hidden";
      const [left, top] = this.spot(at);
      el.style.translate = `${(offset[0] + left - x).toFixed(2)}px ${(offset[1] + top - y).toFixed(2)}px`;
    }
  }

  halt() {
    cancelAnimationFrame(this.gliding?.frame);
    this.gliding = undefined;
  }

  glide(to) {
    const goal = { ...this.goal, ...to };
    this.halt();
    const from = { ...this.camera };
    const began = performance.now();
    const time = matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 400;
    const glide = { to: goal };
    this.gliding = glide;
    const step = () => {
      const t = time ? Math.min(1, (performance.now() - began) / time) : 1;
      const ease = 1 - (1 - t) ** 3;
      const mix = (a, b) => a + (b - a) * ease;
      this.camera = {
        turn: mix(from.turn, goal.turn),
        tilt: mix(from.tilt, goal.tilt),
        zoom: from.zoom * (goal.zoom / from.zoom) ** ease,
        target: from.target.map((v, i) => mix(v, goal.target[i])),
      };
      this.draw();
      if (t < 1) glide.frame = requestAnimationFrame(step);
      else this.gliding = undefined;
    };
    step();
  }

  zoomTo(zoom) {
    this.glide({ zoom: within(zoom, ...ZOOM_RANGE) });
    this.remember();
  }

  local(ev) {
    const box = this.canvas.getBoundingClientRect();
    return [ev.clientX - box.left - (box.width - this.inset) / 2, ev.clientY - box.top - box.height / 2];
  }

  shift(dx, dy) {
    const { right, down } = this.axes();
    const scale = this.fit * this.camera.zoom;
    const [x0, x1, y0, y1] = this.scene.box;
    const limits = [[x0, x1], [y0, y1], this.depths];
    this.camera.target = this.camera.target.map((v, i) => within(v - (right[i] * dx + down[i] * dy) / scale, Math.min(v, limits[i][0]), Math.max(v, limits[i][1])));
  }

  scaleAt([x, y], factor) {
    const zoom = within(this.camera.zoom * factor, ...ZOOM_RANGE);
    const real = zoom / this.camera.zoom;
    this.camera.zoom = zoom;
    this.shift(x * (1 - real), y * (1 - real));
  }

  pivot() {
    const { ray } = this.axes();
    if (ray[2] < 0.2) return;
    const lift = (this.home().target[2] - this.camera.target[2]) / ray[2];
    this.camera.target = this.camera.target.map((v, i) => v + ray[i] * lift);
  }

  find(ev) {
    this.aim();
    const door = this.view.doorAt(this.local(ev), ev.pointerType === "touch");
    if (door) return { control: { run: () => this.toggleDoor(door.id) }, exact: true, door };
    let blocker;
    for (const pick of this.view.under(this.local(ev))) {
      const control = this.control(pick);
      if (control) return { control, exact: true };
      if (pick.kind !== "furniture" || pick.ref.outside === true) continue;
      blocker = pick.ref;
      break;
    }
    const spot = blocker ? [blocker.x, blocker.y] : this.view.ray[2] > 0.02 && this.view.ground(this.base);
    const area = spot && (this.floor.areas ?? []).find((a) => inside(a.points, spot[0], spot[1]));
    return area && { control: this.control({ kind: "area", ref: area }) };
  }

  aims(ev) {
    const path = ev.composedPath();
    return !path.includes(this.tools) && path.some((el) => el.classList?.contains("stage")) && !path.some((el) => el.localName === "button");
  }

  mousedown(ev) {
    if (ev.button !== 1 || !this.on || !this.aims(ev)) return;
    ev.preventDefault();
    ev.stopPropagation();
  }

  pointerdown(ev) {
    this.swallow = false;
    if (!this.on || !this.scene || !this.aims(ev)) return;
    if (ev.isPrimary) this.pointers.clear();
    this.pointers.set(ev.pointerId, this.local(ev));
    if (this.pointers.size === 2) {
      this.release();
      this.halt();
      this.pinching = true;
      this.grab(ev);
      return;
    }
    if (this.pointers.size > 2 || (ev.pointerType === "mouse" && ev.button > 1)) return;
    const middle = ev.pointerType === "mouse" && ev.button === 1;
    if (middle) ev.stopPropagation();
    this.drag = { id: ev.pointerId, x: ev.clientX, y: ev.clientY, pan: middle || ev.shiftKey, type: ev.pointerType };
    if (middle || ev.composedPath().some((el) => el.classList?.contains("item"))) return;
    const press = this.find(ev);
    if (!press) return;
    this.drag.press = press.control;
    if (press.control.hold) {
      this.holding = setTimeout(() => {
        if (this.drag && !this.drag.active) this.drag.held = true;
      }, HOLD_MS);
    }
  }

  grab(ev) {
    this.card.toggleAttribute("orbit-drag", true);
    for (const id of this.pointers.keys()) {
      try {
        this.canvas.closest(".plan").setPointerCapture(id);
      } catch {}
    }
    ev.stopPropagation();
  }

  pointermove(ev) {
    const { drag } = this;
    if (this.pinching && this.pointers.has(ev.pointerId)) {
      const spread = () => {
        const [a, b] = [...this.pointers.values()];
        return { middle: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], size: Math.hypot(a[0] - b[0], a[1] - b[1]) || 1 };
      };
      const was = spread();
      this.pointers.set(ev.pointerId, this.local(ev));
      const now = spread();
      this.shift(now.middle[0] - was.middle[0], now.middle[1] - was.middle[1]);
      this.scaleAt(now.middle, now.size / was.size);
      this.schedule();
      return;
    }
    if (!drag) {
      if (ev.pointerType === "mouse" && this.on && this.scene) this.hover(ev);
      return;
    }
    if (ev.pointerId !== drag.id) return;
    if (drag.type === "mouse" && ev.buttons === 0) {
      this.release();
      return;
    }
    const [dx, dy] = [ev.clientX - drag.x, ev.clientY - drag.y];
    if (!drag.active) {
      if (Math.hypot(dx, dy) < THRESHOLD) return;
      this.halt();
      if (!drag.pan) this.pivot();
      Object.assign(drag, { active: true, x: ev.clientX, y: ev.clientY, turn: this.camera.turn, tilt: this.camera.tilt });
      this.grab(ev);
      return;
    }
    ev.stopPropagation();
    if (drag.pan) {
      this.shift(dx, dy);
      Object.assign(drag, { x: ev.clientX, y: ev.clientY });
    } else {
      this.camera.turn = drag.turn - (dx / this.size[0]) * TURN_PER_WIDTH;
      this.camera.tilt = within(drag.tilt + (dy / this.size[1]) * TILT_PER_HEIGHT, 0, 90);
    }
    this.schedule();
  }

  hover(ev) {
    const marker = ev.composedPath().some((el) => el.classList?.contains("item"));
    const found = !marker && this.aims(ev) ? this.find(ev) : undefined;
    this.card.toggleAttribute("orbit-target", found?.exact === true);
    if (this.view.swinging.hover(found?.door)) this.schedule();
  }

  pointerup(ev) {
    this.pointers.delete(ev.pointerId);
    if (this.pinching) {
      if (this.pointers.size) return;
      this.pinching = false;
      this.card.removeAttribute("orbit-drag");
      this.remember();
      this.skip();
      return;
    }
    const { drag } = this;
    if (drag?.id !== ev.pointerId) return;
    const up = ev.type === "pointerup";
    if (up && drag.active) this.skip();
    else if (up && drag.press) this.press(drag.press, drag.held);
    this.release();
  }

  pointercancel(ev) {
    this.pointerup(ev);
  }

  press(control, held) {
    clearTimeout(this.waiting?.timer);
    if (held) control.run("hold");
    else if (!control.twice) control.run("tap");
    else if (this.waiting) {
      this.waiting = undefined;
      control.run("double_tap");
    } else {
      this.waiting = { timer: setTimeout(() => {
        this.waiting = undefined;
        control.run("tap");
      }, DOUBLE_MS) };
    }
  }

  skip() {
    this.swallow = true;
    setTimeout(() => (this.swallow = false), 0);
  }

  release() {
    clearTimeout(this.holding);
    if (this.drag?.active) this.remember();
    this.drag = undefined;
    this.card.removeAttribute("orbit-drag");
  }

  wheel(ev) {
    if (!this.on || !this.scene || !this.aims(ev)) return;
    ev.preventDefault();
    this.halt();
    const lines = ev.deltaMode === 1 ? 16 : 1;
    this.scaleAt(this.local(ev), Math.exp(-ev.deltaY * lines * (ev.ctrlKey ? 0.01 : 0.0015)));
    this.schedule();
    clearTimeout(this.settling);
    this.settling = setTimeout(() => this.remember(), 300);
  }

  keydown(ev) {
    if (ev.key !== "Escape" || !this.on || this.card._zoomedAreaId !== undefined || !this.scene) return;
    this.glide(this.home());
    this.remember();
  }

  click(ev) {
    if (!this.swallow) return;
    this.swallow = false;
    ev.stopPropagation();
    ev.preventDefault();
  }
}

function middle(points) {
  let [area, x, y] = [0, 0, 0];
  points.forEach((p, i) => {
    const q = points[(i + 1) % points.length];
    const cross = p.x * q.y - q.x * p.y;
    area += cross;
    x += (p.x + q.x) * cross;
    y += (p.y + q.y) * cross;
  });
  return [x / (3 * area), y / (3 * area)];
}

customElements.whenDefined(TAG).then(() => {
  const proto = customElements.get(TAG).prototype;
  const { updated } = proto;
  const orbits = new WeakMap();
  proto.updated = function (...args) {
    updated?.apply(this, args);
    if (!this.shadowRoot || !this._config) return;
    if (!orbits.has(this)) {
      orbits.set(this, new Orbit(this));
      this.requestUpdate();
    }
    const orbit = orbits.get(this);
    if (orbit.stopped) return;
    try {
      orbit.sync();
    } catch (error) {
      orbit.stop(error.stack ?? error);
    }
  };
  const refresh = (root) => {
    for (const el of root.querySelectorAll("*")) {
      if (el.localName === TAG) el.requestUpdate();
      if (el.shadowRoot) refresh(el.shadowRoot);
    }
  };
  refresh(document);
});
