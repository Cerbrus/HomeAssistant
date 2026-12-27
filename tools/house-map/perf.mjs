import { open } from "./stage.mjs";

const [, , engine = "firefox", runs = "3"] = process.argv;
const FLOORS = ["Ground", "First", "Attic", "House"];
const STYLES = ["Solid", "Transparent", "Outline", "Wireframe"];

const watch = () => {
  const BLOCKED_MS = 50;
  const started = performance.now();
  const since = () => Math.round(performance.now() - started);
  const seen = { blocks: [] };
  window.perf = seen;
  let beat = started;
  const channel = new MessageChannel();
  channel.port1.onmessage = () => {
    const now = performance.now();
    if (now - beat > BLOCKED_MS) seen.blocks.push([Math.round(beat - started), Math.round(now - beat)]);
    beat = now;
    const view = window.orbit?.view;
    if (view?.renderer.info.render.frame) seen.first ??= since();
    if (view?.look.textured) seen.textured ??= since();
    setTimeout(() => channel.port2.postMessage(0), 2);
  };
  channel.port2.postMessage(0);
  const turn = () => {
    const { orbit } = window;
    if (orbit?.view?.look.dressing.value === 1) return;
    if (orbit?.view) {
      orbit.camera.turn += 1;
      orbit.draw();
    }
    requestAnimationFrame(turn);
  };
  requestAnimationFrame(turn);
};

const frame = () => {
  const { orbit } = window;
  const gl = orbit.view.renderer.getContext();
  const pixel = new Uint8Array(4);
  const start = orbit.camera.turn;
  const batch = () => {
    const from = performance.now();
    for (let i = 0; i < 24; i++) {
      orbit.camera.turn = start + i * 15;
      orbit.draw();
    }
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel);
    return (performance.now() - from) / 24;
  };
  batch();
  const times = Array.from({ length: 5 }, batch).sort((a, b) => a - b);
  orbit.camera.turn = start;
  orbit.draw();
  return times[2];
};

const median = (list) => [...list].sort((a, b) => a - b)[Math.floor(list.length / 2)];
const loads = [];
for (let run = 0; run < Number(runs); run++) {
  const { browser, page, button, errors } = await open(1920, 956, undefined, { engine, shown: true, scale: 1.5, watch });
  const { first, textured, blocks } = await page.evaluate(() => window.perf);
  const frozen = blocks.filter(([from]) => from >= first).map(([, long]) => long);
  loads.push({ first, textured, frozen: frozen.reduce((sum, long) => sum + long, 0) });
  if (run === 0) {
    console.log(await page.evaluate(() => {
      const gl = window.orbit.view.renderer.getContext();
      const names = gl.getExtension("WEBGL_debug_renderer_info");
      return `${navigator.userAgent.match(/(Firefox|Chrome)\/[\d.]+/)[0]}, ${gl.getParameter(names ? names.UNMASKED_RENDERER_WEBGL : gl.RENDERER)}, ${gl.drawingBufferWidth}x${gl.drawingBufferHeight}`;
    }));
  }
  console.log(`load ${run + 1}: first picture ${first} ms, textures ${textured} ms, blocked after the first picture: ${frozen.join(" ") || "never"}`);
  if (run === Number(runs) - 1) {
    console.log(`ms per frame while turning: ${STYLES.join(", ")}`);
    for (const floor of FLOORS) {
      const row = [];
      for (const style of STYLES) {
        await button(floor);
        await button(style);
        await page.waitForTimeout(600);
        row.push((await page.evaluate(frame)).toFixed(1));
      }
      console.log(`${floor}: ${row.join(" ")}`);
    }
  }
  if (errors.length) console.log(errors.join("\n"));
  await browser.close();
}
console.log(`median of ${runs}: first picture ${median(loads.map((load) => load.first))} ms, textures ${median(loads.map((load) => load.textured))} ms, blocked after the first picture ${median(loads.map((load) => load.frozen))} ms`);
