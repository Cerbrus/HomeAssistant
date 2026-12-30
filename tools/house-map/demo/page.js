{
  const film = window.film = { on: false, now: 0, next: -1, queue: new Map(), lacking: new Set(), drawn: new Set() };
  const [raf, caf, clock] = [requestAnimationFrame.bind(window), cancelAnimationFrame.bind(window), performance.now.bind(performance)];
  performance.now = () => (film.on ? film.now : clock());
  window.requestAnimationFrame = (act) => {
    if (!film.on) return raf(act);
    film.queue.set(film.next, act);
    return film.next--;
  };
  window.cancelAnimationFrame = (id) => (id < 0 ? film.queue.delete(id) : caf(id));

  class Icon extends HTMLElement {
    static observedAttributes = ["icon"];
    attributeChangedCallback(_, __, value) { this.icon = value; }
    get icon() { return this.kept; }
    set icon(value) {
      this.kept = value;
      this.paint();
    }
    connectedCallback() {
      if (Object.hasOwn(this, "icon")) {
        const { icon } = this;
        delete this.icon;
        this.icon = icon;
      }
      this.paint();
    }
    paint() {
      const name = (this.kept ?? "").replace("mdi:", "");
      const path = window.icons[name] ?? "";
      if (name && !path) film.lacking.add(name);
      const root = this.shadowRoot ?? this.attachShadow({ mode: "open" });
      Object.assign(this.style, { display: "inline-flex", width: "var(--mdc-icon-size, 24px)", height: "var(--mdc-icon-size, 24px)" });
      root.innerHTML = `<svg viewBox="0 0 24 24" style="width:100%;height:100%;display:block" fill="currentColor"><path d="${path}"/></svg>`;
    }
  }
  customElements.define("ha-icon", Icon);
  customElements.define("ha-card", class extends HTMLElement {
    connectedCallback() { this.style.cssText = "display: block; background: var(--card-background-color)"; }
  });

  const THEME = {
    "--house-card-height": "100vh", "--primary-text-color": "#e1e1e1", "--primary-color": "#009ac7", "--primary-background-color": "#111", "--card-background-color": "#1c1c1c", "--secondary-background-color": "#282828",
    "--divider-color": "#e1e1e11f", "--secondary-text-color": "#9b9b9b", "--disabled-text-color": "#6f6f6f", "--state-active-color": "#ffc107",
  };
  const THUMB = 16;
  const SWITCHED_BY = { "script.toggle_bathroom_fan": "switch.bathroom_fan" };
  const card = () => document.querySelector("house-card");
  const flat = () => !("slicer" in card().view);
  film.space = () => card().view;
  const style = (textContent) => card().shadowRoot.append(Object.assign(document.createElement("style"), { textContent }));

  film.set = (id, state, attributes = {}) => {
    const { hass } = card();
    card().hass = { ...hass, states: { ...hass.states, [id]: { entity_id: id, state, attributes: { ...hass.states[id]?.attributes, ...attributes } } } };
  };

  film.prepare = (overlay) => {
    for (const [name, value] of Object.entries(THEME)) document.body.style.setProperty(name, value);
    document.body.style.fontFamily = '"Segoe UI", sans-serif';
    document.body.insertAdjacentHTML("beforeend", `<div class="film">${overlay}</div>`);
    style(".orbit-time { visibility: hidden !important; } .tools { user-select: none; }");
    const space = film.space();
    const travel = space.travel.bind(space);
    space.travel = (moment) => moment && travel(moment);
    film.travel = (hours) => travel(new Date(2026, 5, 21, 0, Math.round(hours * 60)));
    film.travel(9);
    Object.defineProperty(space.view, "turned", { get: () => -Infinity, set() {} });
    card().hass = {
      ...card().hass,
      callService: async (_, __, { entity_id }) => {
        const id = SWITCHED_BY[entity_id] ?? entity_id;
        film.set(id, card().hass.states[id].state === "on" ? "off" : "on");
      },
    };
    film.set("sensor.octoprint_current_state", "Printing");
    film.set("sensor.canon_ts5100_series", "idle");
    film.set("switch.bathroom_fan", "off");
  };

  film.showTime = () => style(".orbit-time { visibility: visible !important; }");

  film.hideTools = () => style(".tools, .tools * { visibility: hidden !important; }");

  film.view = (camera) => {
    film.space().pose(camera);
  };

  film.start = () => {
    film.now = clock();
    film.on = true;
  };

  const middle = (el) => {
    const { left, top, width, height } = el.getBoundingClientRect();
    return [left + width / 2, top + height / 2];
  };

  film.at = (target) => {
    const space = film.space();
    const root = card().shadowRoot;
    if (Array.isArray(target)) {
      const { left, top } = space.canvas.getBoundingClientRect();
      space.aim();
      const [x, y] = space.view.project(target);
      return [left + x, top + y];
    }
    if (target.door) {
      const { swinging } = space.view;
      const index = swinging.doors.findIndex(({ id }) => id === target.door);
      return film.at(swinging.moved(index + 1, swinging.doors[index].handle));
    }
    if (target.marker) return middle(root.querySelector(`.badge[data-id="${target.marker}"]`));
    if (target.clock !== undefined) {
      const input = root.querySelector(".orbit-time .minutes");
      const { left, top, width, height } = input.getBoundingClientRect();
      return [left + THUMB / 2 + (width - THUMB) * (target.clock * 60) / input.max, top + height / 2];
    }
    if (target.slider !== undefined) {
      const { left, top, width, height } = space.scale.getBoundingClientRect();
      return [left + width / 2, top + height * target.slider];
    }
    if (target.cube) {
      const spot = root.querySelector(`.view-cube .spot[data-view="${target.cube}"]`);
      const { a, d, e, f } = spot.getScreenCTM();
      const corners = spot.getAttribute("d").split("Z")[0].slice(1).split("L").map((corner) => corner.split(" ").map(Number));
      const [x, y] = [0, 1].map((k) => corners.reduce((sum, corner) => sum + corner[k] / corners.length, 0));
      return [a * x + e, d * y + f];
    }
    if (target.text) return middle([...root.querySelectorAll("button")].find((el) => el.offsetWidth && el.textContent.trim() === target.text));
    return middle(root.querySelector(target.css));
  };

  const advance = (animation, ms) => {
    if (animation.playState === "running") animation.pause();
    const { endTime } = animation.effect.getComputedTiming();
    const at = (animation.currentTime ?? 0) + ms;
    if (at >= endTime && endTime !== Infinity) animation.finish();
    else animation.currentTime = at;
  };

  const aim = ({ aside, ...camera }) => {
    const space = film.space();
    Object.assign(space.camera, camera);
    if (aside === undefined) return;
    const { right } = space.axes();
    space.camera.target = space.home().target.map((v, i) => v - right[i] * aside);
  };

  const dress = ({ title, sub, big = false, shown, x, y, seen, press, ripple }) => {
    const [caption, shade, ring, hand] = [".cap", ".shade", ".ring", ".hand"].map((name) => document.querySelector(`.film ${name}`));
    if (title) {
      caption.firstChild.textContent = title;
      caption.lastChild.textContent = sub;
      caption.toggleAttribute("big", big);
    }
    Object.assign(caption.style, { opacity: title ? shown : 0, translate: `0 ${(1 - shown) * 10}px` });
    shade.style.opacity = title && !big ? shown * 0.65 : 0;
    Object.assign(hand.style, { opacity: seen, translate: `${x - 4}px ${y - 2}px`, scale: 1 - 0.15 * press });
    Object.assign(ring.style, { opacity: ripple < 1 ? 0.9 * (1 - ripple) : 0, translate: `${x}px ${y}px`, scale: 0.3 + ripple });
  };

  film.step = (ms, camera, look) => {
    film.now += ms;
    const acts = [...film.queue.values()];
    film.queue.clear();
    for (const act of acts) act(film.now);
    if (!flat()) {
      const space = film.space();
      aim(camera);
      space.draw();
      film.drawn.add(`${space.canvas.width} x ${space.canvas.height}`);
    }
    for (const animation of [...document.getAnimations(), ...card().shadowRoot.getAnimations()]) advance(animation, ms);
    dress(look);
  };

  film.report = () => ({ drawn: [...film.drawn], lacking: [...film.lacking] });
}
