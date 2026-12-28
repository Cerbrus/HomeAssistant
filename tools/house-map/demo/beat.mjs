import { scenes } from "./scenes.mjs";

const FADE = 0.5;
const FIRST = 0.25;
const BEAT = 0.75;
const BAR = 4 * BEAT;

const clock = (t) => `${Math.floor(t / 60)}:${(t % 60).toFixed(2).padStart(5, "0")}`;
const drift = (t, step) => t - Math.round(t / step) * step;
const signed = (v) => (Math.abs(v) < 0.005 ? "on the beat" : `${v > 0 ? "+" : ""}${v.toFixed(2)} s`);

let start = 0;
for (const { name, length, cursor = [] } of scenes) {
  const late = drift(start, BEAT);
  console.log(`${clock(start)}  ${name}, ${length} s, starts ${Math.abs(drift(start, BAR)) < 0.005 ? "on a bar" : signed(late)}`);
  for (const { t, target } of cursor) console.log(`   ${clock(start + t)}  ${signed(drift(start + t - FIRST, BEAT))}  ${JSON.stringify(target)}`);
  start += length - FADE;
}
console.log(`${clock(start + FADE)}  end`);
