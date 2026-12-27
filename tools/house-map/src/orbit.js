import { activity, buildHouse, inside, prepare, span, storeysOf } from "./house.js";
import { View } from "./view.js";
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
const METHODS = ["_activeFloor", "_areaGestures", "_displayConfig", "_furnitureControl", "_onAreaAction", "_onOpeningAction", "_onPanDown", "_onPlanWheel", "_openingPress", "_resetView", "_zoomStep"];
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
:host([fill-page]) .floor-switcher:not(.placed) { top: calc(8px - var(--stage-top, 0px)); right: calc(8px - var(--stage-side, 0px)); max-width: calc(var(--stage-width, 100%) - 16px); }
:host([fill-page]) .zoom-steps { right: calc(8px - var(--stage-side, 0px)); bottom: calc(8px - var(--stage-bottom, 0px)); }
:host([fill-page]) .zoom-out { top: calc(8px - var(--stage-top, 0px)); left: calc(8px - var(--stage-side, 0px)); }
:host([fill-page]:not([orbit])) .stage { box-sizing: border-box; padding-top: 60px; }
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
.orbit-tools { position: absolute; z-index: 1; right: 8px; bottom: 8px; display: none; pointer-events: none; }
:host([orbit]) .orbit-tools { display: block; }
.orbit-busy { position: absolute; z-index: 1; left: 50%; top: 50%; width: 44px; height: 44px; margin: -22px; box-sizing: border-box; display: none; pointer-events: none; border-radius: 50%; border: 4px solid color-mix(in srgb, var(--orbit-ink, #28343e) 25%, transparent); border-top-color: var(--primary-color, #03a9f4); filter: drop-shadow(0 0 3px var(--orbit-paper, #fff)); animation: orbit-busy 0.9s linear infinite; transition: opacity 0.2s, visibility 0s; }
:host([orbit]) .orbit-busy { display: block; }
.orbit-busy[done] { opacity: 0; visibility: hidden; animation-play-state: paused; transition: opacity 0.2s, visibility 0s 0.2s; }
@keyframes orbit-busy { to { rotate: 1turn; } }
@media (prefers-reduced-motion: reduce) { .orbit-busy { animation: none; } }
:host([fill-page]) .orbit-tools { right: calc(8px - var(--stage-side, 0px)); bottom: calc(8px - var(--stage-bottom, 0px)); }
.orbit-slice { position: absolute; right: 0; bottom: 78px; width: 34px; height: 196px; display: none; pointer-events: auto; cursor: ns-resize; touch-action: none; }
:host([whole]) .orbit-slice { display: block; }
.orbit-slice .rail { position: absolute; left: 14px; top: 10px; bottom: 10px; width: 6px; border-radius: 3px; background: var(--card-background-color, #fff); border: 1px solid var(--divider-color, #ccc); box-sizing: border-box; box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2); }
.orbit-slice .kept { position: absolute; left: 14px; top: var(--cut); bottom: 10px; width: 6px; border-radius: 3px; background: var(--primary-color, #03a9f4); }
.orbit-slice .knob { position: absolute; top: var(--cut); left: 7px; width: 20px; height: 20px; margin-top: -10px; box-sizing: border-box; border-radius: 50%; background: var(--primary-color, #03a9f4); border: 3px solid var(--card-background-color, #fff); box-shadow: 0 1px 4px rgba(0, 0, 0, 0.5); }
.orbit-slice .mark { height: 20px; padding: 0 0 0 8px; border: 0; background: none; cursor: pointer; position: absolute; right: 30px; transform: translateY(-50%); font: 500 11px sans-serif; color: var(--primary-text-color); opacity: 0.65; white-space: nowrap; text-shadow: 0 0 3px var(--card-background-color, #fff), 0 0 3px var(--card-background-color, #fff); }
.orbit-slice .mark:is(:hover, :focus-visible) { opacity: 1; color: var(--primary-color, #03a9f4); }
.orbit-slice .mark::after { content: ""; display: inline-block; width: 7px; height: 1px; margin: 0 0 3px 5px; background: currentColor; }
.orbit-slice .share { position: absolute; top: var(--cut); right: 32px; transform: translateY(-50%); padding: 2px 6px; border-radius: 6px; font: 600 12px sans-serif; background: var(--primary-color, #03a9f4); color: #fff; white-space: nowrap; display: none; }
.orbit-slice[held] .share { display: block; }
.orbit-slice[held] .mark { opacity: 0.25; }
${CUBE_STYLE}`;
const SLICE_RAIL = 176;
const SLICE_END = 10;
const SLICE_MS = 450;
const SLICE_KEYS = { ArrowUp: -0.02, ArrowDown: 0.02, PageUp: -0.1, PageDown: 0.1, Home: -1, End: 1 };
const MOST_HIDDEN = 0.99;
const SLICER = `<div class="orbit-slice"><i class="rail"></i><i class="kept"></i><span class="marks"></span><i class="knob" role="slider" tabindex="0" aria-label="Hide the top of the house" aria-orientation="vertical" aria-valuemin="0" aria-valuemax="99"></i><b class="share"></b></div>`;
const ATTIC_CUT = 64;
const STOREY_CUT = 30;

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
      settle: () => {
        this.readout();
        this.remember();
      },
    });
    this.tools = Object.assign(document.createElement("div"), { className: "orbit-tools", innerHTML: SLICER });
    this.tools.append(this.cube.el);
    this.slicer = this.tools.querySelector(".orbit-slice");
    this.knob = this.slicer.querySelector(".knob");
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
    this.hide(0);
    this.busy = Object.assign(document.createElement("div"), { className: "orbit-busy", role: "status", ariaLabel: "Loading the textures" });
    this.busy.toggleAttribute("done", true);
    this.keys = Object.assign(document.createElement("div"), { className: "orbit-keys" });
    for (const type of ["mousedown", "pointerdown", "pointermove", "pointerup", "pointercancel", "click", "keydown"]) {
      root.addEventListener(type, (ev) => this[type](ev), true);
    }
    root.addEventListener("wheel", (ev) => this.wheel(ev), { capture: true, passive: false });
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
    const indoors = (plan) => ({ ...plan, items: (plan.items ?? []).filter(({ ceiling, facing }) => !ceiling || facing), furniture: (plan.furniture ?? []).filter((piece) => !piece.outside) });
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
      this.slideTo(0);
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
    if (this.canvas) {
      this.ownButtons.forEach((button, i) => rename(button, ["Normal", "Line art"][i]));
      this.halt();
      cancelAnimationFrame(this.frame);
      this.resize?.disconnect();
      for (const { el } of this.anchors ?? []) Object.assign(el.style, { translate: "", visibility: "" });
      for (const el of [this.canvas, this.keys, this.busy, ...(this.buttons ?? []).map(({ button }) => button)]) el?.remove();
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
    const { low, height, tall } = this.scene;
    return [low - tall, height + tall];
  }

  home() {
    return { zoom: 1, target: [...this.scene.centre] };
  }

  remember() {
    const { turn, tilt, zoom, target } = { ...this.goal, ...this.before };
    localStorage.setItem(this.memory, JSON.stringify({ turn: turn % 360, tilt, zoom, target }));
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
      target: limits.map((limit, i) => number(saved.target?.[i], target[i], ...limit)),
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
    if (!on) {
      if (!this.anchors) return;
      this.camera = this.goal;
      this.halt();
      for (const { el } of this.anchors) Object.assign(el.style, { translate: "", visibility: "" });
      if (this.degrees) this.degrees.data = String((card._config.rotation ?? 0) % 360);
      this.anchors = undefined;
      return;
    }
    if (this.canvas.parentNode !== zoom) {
      zoom.prepend(this.canvas, this.keys);
    }
    const stage = zoom.closest(".plan");
    if (this.tools.parentNode !== stage) stage.append(this.tools, this.busy);
    const floor = card._activeFloor(card._config);
    card.toggleAttribute("whole", floor.whole === true);
    const states = card.hass?.states ?? {};
    const shown = [floor, ...storeysOf(card._config.floors ?? [], floor).below];
    const watched = shown.flatMap((f) => [...(f.furniture ?? []).map((piece) => piece.entity), ...(f.openings ?? []).map((o) => o.shutterEntity)]).filter(Boolean);
    const key = JSON.stringify([floor.id, ...new Set(watched)].map((id) => [id, activity(states[id]), states[id]?.attributes.current_position]));
    let journey;
    if (key !== this.key || card._config !== this.config) {
      const moved = floor.id !== this.floor?.id;
      const climb = (floor.base ?? 0) - (this.floor?.base ?? 0);
      const scale = this.arrived && this.fit;
      this.key = key;
      if (card._config !== this.config) prepare(card._config, states);
      this.config = card._config;
      this.floor = floor;
      this.scene = buildHouse(card._config, floor, states);
      this.view.load(this.scene);
      if (floor.whole) this.markSlice();
      this.label();
      if (moved) {
        const { turn, tilt, zoom, target } = { ...this.goal, ...this.before };
        this.room = undefined;
        this.before = undefined;
        this.halt();
        if (this.arrived) {
          this.camera = { turn, tilt, zoom: (zoom * scale) / this.fit, target: [target[0], target[1], target[2] - climb] };
          journey = { zoom, target: this.home().target };
        } else this.camera = this.recall();
        this.arrived = true;
      }
    }
    this.measure();
    if (journey) this.glide(journey);
    this.follow();
    this.draw();
    if (!this.drag?.active) this.readout();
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
    this.slideTo((ev.clientY - this.slicer.getBoundingClientRect().top - SLICE_END) / SLICE_RAIL, 0);
  }

  slideTo(share, time = matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : SLICE_MS) {
    cancelAnimationFrame(this.sliding);
    const from = this.hidden;
    const began = performance.now();
    const step = () => {
      const t = time ? Math.min(1, (performance.now() - began) / time) : 1;
      this.hide(from + (share - from) * (1 - (1 - t) ** 3));
      if (t < 1) this.sliding = requestAnimationFrame(step);
    };
    step();
  }

  hide(share) {
    this.hidden = within(share, 0, MOST_HIDDEN);
    const shown = `${Math.round(this.hidden * 100)}% hidden`;
    this.slicer.style.setProperty("--cut", `${this.hidden * SLICE_RAIL + SLICE_END}px`);
    this.slicer.querySelector(".share").textContent = shown;
    this.knob.setAttribute("aria-valuenow", Math.round(this.hidden * 100));
    this.knob.setAttribute("aria-valuetext", shown);
    if (this.scene) this.schedule();
  }

  markSlice() {
    const { tall } = this.scene;
    const floors = this.card._config.floors.filter(({ whole }) => !whole);
    const stops = floors.map(({ short, name, base = 0 }, i) => [short ?? name, floors[i + 1] ? floors[i + 1].base - STOREY_CUT : base + ATTIC_CUT]);
    this.slicer.querySelector(".marks").replaceChildren(...[...stops, ["Roof", tall]].map(([name, top]) => {
      const share = 1 - top / tall;
      const mark = Object.assign(document.createElement("button"), { type: "button", className: "mark", textContent: name });
      mark.dataset.share = share;
      mark.style.top = `${share * SLICE_RAIL + SLICE_END}px`;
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
      this.glide({ zoom: within(Math.min(...this.size) / (2 * radius) / this.fit, ...ZOOM_RANGE), target: [...centre, this.scene.height / 4] });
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
      ...(floor.openings ?? []).map((ref) => ({ kind: "opening", ref, at: [ref.x, ref.y, Object.values(span(ref, this.scene.height)).reduce((a, b) => a + b) / 2], name: name(ref.entity ?? ref.shutterEntity) ?? ref.type })),
      ...(floor.furniture ?? []).map((ref) => ({ kind: "furniture", ref, at: [ref.x, ref.y, (ref.elevation?.from ?? 0) + (ref.height3d ?? 0) / 2] })),
      ...(floor.areas ?? []).filter((a) => GESTURES.some((g) => shaped(a[`${g}_action`]))).map((ref) => ({ kind: "area", ref, at: [...middle(ref.points), 0], name: ref.name })),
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
    const stage = plan.parentNode;
    const { style } = this.card;
    style.setProperty("--stage-side", `${plan.offsetLeft}px`);
    style.setProperty("--stage-top", `${plan.offsetTop}px`);
    style.setProperty("--stage-bottom", `${stage.clientHeight - plan.offsetTop - plan.offsetHeight}px`);
    style.setProperty("--stage-width", `${stage.clientWidth}px`);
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
    const items = new Map((this.floor.items ?? []).map((i) => [i.id, [i.x, i.y, i.elevation?.from ?? 0]]));
    const facing = new Map((this.floor.items ?? []).map((i) => [i.id, i.facing]));
    const levels = new Map((this.floor.items ?? []).filter(({ ceiling }) => ceiling).map(({ id, level, ceiling }) => [id, [level, ceiling]]));
    const named = new Set((this.floor.items ?? []).filter((i) => i.showName && !i.readings).map((i) => i.id));
    const texts = new Map((this.floor.texts ?? []).map((t) => [t.id, [t.x, t.y, 0]]));
    const areas = [...(this.floor.areas ?? [])];
    const areaOf = (el) => {
      const at = areas.findIndex((a) => a.name === el.textContent.trim());
      if (at < 0) return undefined;
      const [{ points, nameHeight = ROOM_NAME_HEIGHT }] = areas.splice(at, 1);
      return [...middle(points), nameHeight];
    };
    const from = (value, size, offset) => (value.endsWith("%") ? (parseFloat(value) / 100) * size : offset());
    this.anchors = [
      ...[...root.querySelectorAll(".items .item[data-id]")].map((el) => [el, items.get(el.dataset.id)]),
      ...[...root.querySelectorAll(".items .text[data-id]")].map((el) => [el, texts.get(el.dataset.id)]),
      ...[...root.querySelectorAll(".items .area-label")].map((el) => [el, areaOf(el)]),
    ].filter(([, at]) => at).map(([el, at]) => ({
      el, at, facing: facing.get(el.dataset.id), level: levels.get(el.dataset.id), named: named.has(el.dataset.id), x: from(el.style.left, plan.width, () => el.offsetLeft), y: from(el.style.top, plan.height, () => el.offsetTop),
    }));
    this.degrees = [...(root.querySelector(".view-rotation output")?.childNodes ?? [])].find((n) => n.nodeType === 3 && /^\d+$/.test(n.data));
    for (const button of root.querySelectorAll(".view-reset, .zoom-steps button")) button.disabled = false;
  }

  schedule() {
    this.frame ||= requestAnimationFrame(() => {
      this.frame = 0;
      if (this.on && this.scene) this.draw();
    });
  }

  get fit() {
    const { radius, tall } = this.scene;
    const [w, h] = this.size;
    return Math.min(w / (2 * radius), h / (2 * (radius * Math.sin(START_TILT * RAD) + (tall / 2) * Math.cos(START_TILT * RAD) + 6)));
  }

  axes({ turn, tilt } = this.camera) {
    const angle = ((this.card._config.rotation ?? 0) + 45 + turn) * RAD;
    const [c, s, up, flat] = [Math.cos(angle), Math.sin(angle), Math.sin(tilt * RAD), Math.cos(tilt * RAD)];
    return { c, s, up, flat, right: [c, -s, 0], down: [s * up, c * up, -flat], ray: [s * flat, c * flat, up] };
  }

  aim() {
    this.view.aim(this.axes(), this.camera.target, this.fit * this.camera.zoom, this.size);
  }

  get cut() {
    return this.floor.whole && this.hidden ? (1 - this.hidden) * this.scene.tall : 1e6;
  }

  seen({ at, facing, level }) {
    const { cut, view: { ray } } = this;
    if (level && cut <= level[1]) return cut > level[0];
    return facing ? at[2] < cut && facing[0] * ray[0] + facing[1] * ray[1] > 0 : !level;
  }

  spot([x, y, z]) {
    return this.view.project([x, y, Math.min(z, this.cut)]);
  }

  declutter() {
    const { view } = this;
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
      const [x, y] = view.project(at);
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
    view.slice(this.cut);
    this.cube.draw(this.axes());
    if (view.draw({ style, paper, ink })) this.schedule();
    this.busy.toggleAttribute("done", !view.stalling);
    this.declutter();
    for (const anchor of [...this.anchors, ...this.stops]) {
      const { el, at, facing, level, x, y } = anchor;
      if (facing || level) el.style.visibility = this.seen(anchor) ? "" : "hidden";
      const [left, top] = this.spot(at);
      el.style.translate = `${(offset[0] + left - x).toFixed(2)}px ${(offset[1] + top - y).toFixed(2)}px`;
    }
  }

  readout() {
    const degrees = String(((Math.round((this.card._config.rotation ?? 0) + this.camera.turn) % 360) + 360) % 360);
    if (this.degrees && this.degrees.data !== degrees) this.degrees.data = degrees;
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
      else {
        this.gliding = undefined;
        this.readout();
      }
    };
    step();
  }

  zoomTo(zoom) {
    this.glide({ zoom: within(zoom, ...ZOOM_RANGE) });
    this.remember();
  }

  local(ev) {
    const box = this.canvas.getBoundingClientRect();
    return [ev.clientX - box.left - box.width / 2, ev.clientY - box.top - box.height / 2];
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
    const lift = (this.scene.height / 2 - this.camera.target[2]) / ray[2];
    this.camera.target = this.camera.target.map((v, i) => v + ray[i] * lift);
  }

  find(ev) {
    this.aim();
    let blocker;
    for (const pick of this.view.under(this.local(ev))) {
      const control = this.control(pick);
      if (control) return { control, exact: true };
      if (pick.kind !== "furniture" || pick.ref.outside === true) continue;
      blocker = pick.ref;
      break;
    }
    const spot = blocker ? [blocker.x, blocker.y] : this.view.ray[2] > 0.02 && this.view.ground();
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
    this.card.toggleAttribute("orbit-target", !marker && this.aims(ev) && !!this.find(ev)?.exact);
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
    if (this.drag?.active) {
      this.readout();
      this.remember();
    }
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
