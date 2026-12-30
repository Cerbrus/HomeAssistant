import { span, mix } from "./film.mjs";

const MORNING = 7;
const EVENING = 22.6;

export const scenes = [
  {
    name: "01-intro", length: 8,
    async setup(s) { await s.button("Roof"); await s.hideTools(); await s.view({ turn: 62, tilt: 14, zoom: 0.82 }); },
    camera: [{ at: [0, 8], turn: -22, tilt: 30, zoom: 0.95, aside: 190, linear: true }],
    captions: [{ at: [0.6, 7.6], title: "House map", sub: "A live 3D model of the house, in Home Assistant", big: true }],
  },
  {
    name: "02-around", length: 15.5,
    async setup(s) { await s.button("Ground"); await s.view({ turn: 0, tilt: 35 }); },
    cursor: [
      { t: 1, target: [430, 480, 0] },
      { t: 3.25, target: [430, 480, 0] },
      { t: 4.75, target: [120, 900, 200], drag: { by: [-300, -50], time: 1.7 } },
      { t: 7.75, target: { cube: "0 0 1" } },
      { t: 10, target: { cube: "1 1 1" } },
      { t: 11.5, target: { css: ".orbit-icon.bare.right" } },
      { t: 13, target: { css: ".orbit-icon.home" } },
    ],
    captions: [
      { at: [0.2, 4.1], title: "Tap a room", sub: "Zoom in, tap again to go back" },
      { at: [4.2, 15], title: "View from any side", sub: "Drag, pinch, or use the view cube" },
    ],
  },
  {
    name: "03-slider", length: 12.5,
    async setup(s) { await s.button("Roof"); await s.view({ turn: 10, tilt: 35 }); },
    camera: [{ at: [0, 12.5], turn: -28, linear: true }],
    cursor: [
      { t: 1, target: { slider: 0 }, slide: [[1.25, 0], [6.4, 0.82], [6.7, 0.82]] },
      { t: 7.75, target: { css: '.mark[data-floor="attic"]' } },
      { t: 9.25, target: { css: '.mark[data-floor="first-floor"]' } },
      { t: 10.75, target: { css: '.mark[data-floor="ground-floor"]' } },
    ],
    captions: [
      { at: [0.3, 6.9], title: "Slice it open", sub: "One slider cuts the house at any height" },
      { at: [7, 12.3], title: "Jump to a floor", sub: "Attic, first floor or ground floor" },
    ],
  },
  {
    name: "04-rooms", length: 14,
    async setup(s) { await s.button("Ground"); await s.hideTools(); await s.view({ turn: 85, tilt: 35, zoom: 1.05 }); },
    camera: [
      { at: [0.2, 3], turn: 62, tilt: 44, zoom: 2.3, target: [170, 740, 50] },
      { at: [3.6, 5.8], turn: 12, tilt: 30, zoom: 3, target: [260, 450, 90] },
      { at: [6.5, 8.4], turn: 10, tilt: 26, zoom: 5, target: [410, 430, 120] },
      { at: [9.1, 11], turn: -45, tilt: 44, zoom: 4.4, target: [610, 510, 115] },
      { at: [11.7, 14], turn: 0, tilt: 35, zoom: 1, target: [340, 503.5, 122.5] },
    ],
    captions: [{ at: [0.3, 13.6], title: "Every room, furnished", sub: "Modelled from measurements and photos" }],
  },
  {
    name: "05-light", length: 8,
    async setup(s) { await s.button("Ground"); await s.showTime(); await s.travel(MORNING); await s.view({ turn: 25, tilt: 48, zoom: 1.15 }); },
    camera: [{ at: [0, 8], turn: -10, linear: true }],
    captions: [{ at: [0.3, 7.6], title: "Real light", sub: "Pick any time: the sun by day, the lamps in the evening" }],
    cursor: [
      { t: 1, target: { css: ".chip" } },
      { t: 1.75, target: { clock: MORNING }, slide: [[1.75, MORNING], [7.3, EVENING]] },
    ],
  },
  {
    name: "06-devices", length: 8,
    async setup(s) {
      await s.button("First");
      await s.set("light.lamp", "off");
      await s.set("switch.lights_office", "off");
      await s.showTime();
      await s.travel(EVENING);
      await s.view({ turn: 108, tilt: 48, zoom: 1.3 });
    },
    camera: [
      { at: [0, 5], turn: 116, linear: true },
      { at: [5.1, 7.4], turn: 135, tilt: 46, zoom: 6.5, target: [480, 928, 362] },
    ],
    cursor: [
      { t: 1.75, target: { marker: "light-office" } },
      { t: 3.25, target: { marker: "light-bedroom" } },
      { t: 4.75, target: { marker: "fan-shower" } },
    ],
    captions: [
      { at: [0.3, 5], title: "Live devices", sub: "Tap a marker to switch a light or a fan" },
      { at: [5.1, 7.6], title: "Down to the tap", sub: "Drawn from photos of the real thing" },
    ],
  },
  {
    name: "07-doors", length: 8,
    async setup(s) { await s.button("Ground"); await s.showTime(); await s.travel(EVENING); await s.view({ turn: -10, tilt: 50, zoom: 1.5, target: [470, 700, 70] }); },
    camera: [{ at: [2.2, 4], turn: -18, tilt: 56, zoom: 3.2, target: [540, 800, 70] }],
    cursor: [
      { t: 1.75, target: { css: ".orbit-doors" } },
      { t: 4.75, target: { door: "o8" } },
      { t: 6.25, target: { door: "o8" } },
    ],
    captions: [{ at: [0.3, 7.6], title: "Doors open", sub: "All at once, or one by its handle" }],
  },
  {
    name: "08-shutters", length: 8,
    async setup(s) {
      await s.button("Roof");
      await s.showTime();
      await s.travel(5);
      await s.set("cover.shutter_front", "closed", { current_position: 0 });
      await s.view({ turn: 20, tilt: 16, zoom: 1.6, target: [250, 980, 170] });
    },
    camera: [{ at: [0, 8], turn: 10, tilt: 14, zoom: 1.75, linear: true }],
    captions: [{ at: [0.3, 7.6], title: "Shutters move along", sub: "The model follows the real position" }],
    async frame(s, t) {
      if (t < 6) await s.travel(mix(5, 9, span(t, 0.4, 5.6)));
      const position = Math.round(mix(0, 100, span(t, 2.4, 6)));
      if (position !== this.position) { this.position = position; await s.set("cover.shutter_front", position ? "open" : "closed", { current_position: position }); }
    },
  },
  {
    name: "09-styles", length: 17,
    async setup(s) { await s.button("Ground"); await s.view({ turn: -30, tilt: 38, zoom: 1.15 }); },
    camera: [{ at: [0, 17], turn: 40, linear: true }],
    cursor: [
      { t: 1, target: { css: ".orbit-walls" } },
      { t: 2.5, target: { css: ".orbit-walls" } },
      { t: 4.75, target: { text: "Transparent" } },
      { t: 7, target: { text: "Outline" } },
      { t: 9.25, target: { text: "Wireframe" } },
      { t: 12.25, target: { text: "2D" } },
    ],
    captions: [
      { at: [0.2, 3.8], title: "Lower walls", sub: "Look over the outer walls into the rooms" },
      { at: [3.9, 11.6], title: "Four styles", sub: "Solid, Transparent, Outline and Wireframe" },
      { at: [11.7, 16.7], title: "Or plain 2D", sub: "The same plan and markers, seen flat" },
    ],
  },
  {
    name: "10-outro", length: 7.5,
    async setup(s) { await s.button("Ground"); await s.hideTools(); await s.view({ turn: 60, tilt: 38, zoom: 0.9 }); },
    camera: [{ at: [0, 7.5], turn: -20, tilt: 24, aside: 170, linear: true }],
    events: [{ t: 0.5, run: (s) => s.slideTo(0, 3000) }],
    captions: [{ at: [2.5, 7.4], title: "House map", sub: "Home Assistant · House Card", big: true }],
  },
];
