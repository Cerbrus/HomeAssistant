import { span, mix } from "./film.mjs";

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
      { t: 1.3, target: [430, 480, 0] },
      { t: 3.4, target: [430, 480, 0] },
      { t: 5.2, target: [120, 900, 200], drag: { by: [-300, -50], time: 1.7 } },
      { t: 8.2, target: { cube: "0 0 1" } },
      { t: 10, target: { cube: "1 1 1" } },
      { t: 11.8, target: { css: ".orbit-icon.bare.right" } },
      { t: 13.4, target: { css: ".orbit-icon.home" } },
    ],
    captions: [
      { at: [0.2, 4.3], title: "Tap a room", sub: "Zoom in, tap again to go back" },
      { at: [4.4, 15], title: "View from any side", sub: "Drag, pinch, or use the view cube" },
    ],
  },
  {
    name: "03-slider", length: 13,
    async setup(s) { await s.button("Roof"); await s.view({ turn: 10, tilt: 35 }); },
    camera: [{ at: [0, 13], turn: -28, linear: true }],
    cursor: [
      { t: 1.4, target: { slider: 0 }, slide: [[1.6, 0], [7.2, 0.82], [7.6, 0.82]] },
      { t: 8.8, target: { css: '.mark[data-floor="attic"]' } },
      { t: 10.2, target: { css: '.mark[data-floor="first-floor"]' } },
      { t: 11.6, target: { css: '.mark[data-floor="ground-floor"]' } },
    ],
    captions: [
      { at: [0.3, 7.8], title: "Slice it open", sub: "One slider cuts the house at any height" },
      { at: [7.9, 12.8], title: "Jump to a floor", sub: "Attic, first floor or ground floor" },
    ],
  },
  {
    name: "04-rooms", length: 16,
    async setup(s) { await s.button("Ground"); await s.hideTools(); await s.view({ turn: 85, tilt: 35, zoom: 1.05 }); },
    camera: [
      { at: [0.2, 3.4], turn: 62, tilt: 44, zoom: 2.3, target: [170, 740, 50] },
      { at: [4.2, 6.8], turn: 12, tilt: 30, zoom: 3, target: [260, 450, 90] },
      { at: [7.6, 9.8], turn: -22, tilt: 34, zoom: 2.9, target: [540, 540, 80] },
      { at: [10.6, 12.8], turn: -12, tilt: 36, zoom: 2.9, target: [450, 90, 60] },
      { at: [13.6, 16], turn: 0, tilt: 35, zoom: 1, target: [340, 503.5, 122.5] },
    ],
    captions: [{ at: [0.3, 15.4], title: "Every room, furnished", sub: "Modelled from measurements and photos" }],
  },
  {
    name: "05-light", length: 8,
    async setup(s) { await s.button("Ground"); await s.showTime(); await s.view({ turn: 25, tilt: 48, zoom: 1.15 }); },
    camera: [{ at: [0, 8], turn: -10, linear: true }],
    captions: [{ at: [0.3, 7.6], title: "Real light", sub: "The sun of that moment by day, the lamps in the evening" }],
    async frame(s, t) { if (t < 7) await s.travel(mix(7, EVENING, span(t, 0.4, 6.6))); },
  },
  {
    name: "06-devices", length: 8,
    async setup(s) {
      await s.button("First");
      await s.set("light.lamp", "off");
      await s.set("switch.lights_office", "off");
      await s.showTime();
      await s.travel(EVENING);
      await s.view({ turn: 15, tilt: 45, zoom: 1.3 });
    },
    camera: [{ at: [0, 8], turn: 5, linear: true }],
    cursor: [
      { t: 2, target: { marker: "light-office" } },
      { t: 3.8, target: { marker: "light-bedroom" } },
      { t: 5.6, target: { marker: "fan-shower" } },
    ],
    captions: [{ at: [0.3, 7.6], title: "Live devices", sub: "Tap a marker to switch a light or a fan" }],
  },
  {
    name: "07-doors", length: 8,
    async setup(s) { await s.button("Ground"); await s.showTime(); await s.travel(EVENING); await s.view({ turn: -14, tilt: 52, zoom: 2.5, target: [530, 790, 70] }); },
    camera: [{ at: [0, 2.4], turn: -18, tilt: 56, zoom: 3.2, target: [540, 800, 70] }],
    cursor: [
      { t: 3, target: { door: "o8" } },
      { t: 5, target: { door: "o9" } },
    ],
    captions: [{ at: [0.3, 7.6], title: "Doors open", sub: "Click a handle, and the light comes along" }],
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
    name: "09-styles", length: 18,
    async setup(s) { await s.button("Ground"); await s.view({ turn: -30, tilt: 38, zoom: 1.15 }); },
    camera: [{ at: [0, 18], turn: 40, linear: true }],
    cursor: [
      { t: 1.4, target: { css: ".orbit-walls" } },
      { t: 3.2, target: { css: ".orbit-walls" } },
      { t: 5.2, target: { text: "Transparent" } },
      { t: 8.2, target: { text: "Outline" } },
      { t: 11.4, target: { text: "Wireframe" } },
      { t: 14.6, target: { text: "2D" } },
    ],
    captions: [
      { at: [0.2, 4.4], title: "Lower walls", sub: "Look over the outer walls into the rooms" },
      { at: [4.5, 13.9], title: "Four styles", sub: "Solid, Transparent, Outline and Wireframe" },
      { at: [14, 17.6], title: "Or plain 2D", sub: "The same plan and markers, seen flat" },
    ],
  },
  {
    name: "10-outro", length: 7,
    async setup(s) { await s.button("Ground"); await s.hideTools(); await s.view({ turn: 60, tilt: 38, zoom: 0.9 }); },
    camera: [{ at: [0, 7], turn: -20, tilt: 24, aside: 170, linear: true }],
    events: [{ t: 0.5, run: (s) => s.slideTo(0, 3000) }],
    captions: [{ at: [2.8, 6.8], title: "House map", sub: "Home Assistant · Easy Floorplan · three.js", big: true }],
  },
];
