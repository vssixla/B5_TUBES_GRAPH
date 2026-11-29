/* Hanya visualisasi: tidak ada implementasi MST di JavaScript. */
const NS = "http://www.w3.org/2000/svg";
function svgEl(tag, attrs = {}) {
  const el = document.createElementNS(NS, tag);
  for (const [key, value] of Object.entries(attrs)) el.setAttribute(key, value);
  return el;
}
const point = (a, b, c, t) => ({
  x: (1 - t) ** 2 * a.x + 2 * (1 - t) * t * c.x + t * t * b.x,
  y: (1 - t) ** 2 * a.y + 2 * (1 - t) * t * c.y + t * t * b.y,
});
function distance(p, a, b) {
  const dx = b.x - a.x,
    dy = b.y - a.y;
  const t = Math.max(
    0,
    Math.min(
      1,
      ((p.x - a.x) * dx + (p.y - a.y) * dy) / (dx * dx + dy * dy || 1),
    ),
  );
  return Math.hypot(p.x - a.x - t * dx, p.y - a.y - t * dy);
}

export function makeRoutes(nodes, edges) {
  const map = new Map(nodes.map((n) => [n.node_id, n])),
    used = new Map(),
    routes = new Map();
  // Lengkungan deterministik. Penalti terbesar: garis melewati node lain.
  for (const edge of edges) {
    const pair = [edge.source, edge.target].sort(),
      key = pair.join("|");
    const a = map.get(pair[0]),
      b = map.get(pair[1]);
    const dx = b.x - a.x,
      dy = b.y - a.y,
      len = Math.hypot(dx, dy),
      nx = -dy / len,
      ny = dx / len;
    const previous = used.get(key) || [];
    const offsets = [0];
    for (let i = 1; i <= 18; i++) offsets.push(i * 38, -i * 38);
    let best = null;
    for (const offset of offsets) {
      if (previous.some((v) => Math.abs(v - offset) < 70)) continue;
      const c = {
        x: (a.x + b.x) / 2 + nx * offset,
        y: (a.y + b.y) / 2 + ny * offset,
      };
      const samples = Array.from({ length: 61 }, (_, i) =>
        point(a, b, c, i / 60),
      );
      let collisions = 0,
        outside = 0;
      for (const n of nodes) {
        if (pair.includes(n.node_id)) continue;
        if (samples.some((p, i) => i && distance(n, samples[i - 1], p) < 32))
          collisions++;
      }
      for (const p of samples)
        if (p.x < 110 || p.x > 1490 || p.y < 228 || p.y > 1260) outside++;
      const score = collisions * 1e7 + outside * 1e4 + Math.abs(offset);
      if (!best || score < best.score)
        best = { c, offset, score, samples, collisions };
    }
    previous.push(best.offset);
    used.set(key, previous);
    routes.set(edge.edge_id, {
      d: `M ${a.x},${a.y} Q ${best.c.x},${best.c.y} ${b.x},${b.y}`,
      label: point(a, b, best.c, 0.5),
      collisions: best.collisions,
    });
  }
  return routes;
}

// Batas citra yang dipotong dalam koordinat model kabel. N01 pada citra (1162, 1069) berimpit dengan N01 pada model (1203, 1202).
const plan = { x: 41, y: 133, width: 1525, height: 1175 };
const fitBox = [plan.x, plan.y, plan.width, plan.height];
const meters = (cm) =>
  (cm / 100).toLocaleString("id-ID", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });

export class GraphView {
  constructor(container, data, routes, onSelect, onMove) {
    this.data = data;
    this.onMove = onMove;
    this.box = [...fitBox];
    this.svg = svgEl("svg", {
      viewBox: fitBox.join(" "),
      role: "group",
      "aria-label": "Denah graf komunikasi dua lantai",
    });
    this.svg.append(
      svgEl("image", {
        href: "denah.png",
        ...plan,
        class: "denah",
      }),
    );
    this.edgeEls = new Map();
    this.nodeEls = new Map();
    const wires = svgEl("g"),
      marks = svgEl("g"),
      devices = svgEl("g");
    this.highlightRoute = svgEl("path", {
      class: "physical-route",
      fill: "none",
    });
    this.svg.append(wires, this.highlightRoute, marks, devices);
    this.nodeMap = new Map(data.nodes.map((n) => [n.node_id, n]));
    for (const edge of data.edges) {
      const route = routes.get(edge.edge_id);
      const group = svgEl("g", { "data-edge": edge.edge_id, class: "wire" });
      const title = svgEl("title");
      const line = svgEl("path", { d: route.d, class: "line" });
      const hit = svgEl("path", { d: route.d, class: "hit" });
      group.append(title, line, hit);
      group.addEventListener("click", () => onSelect("edge", edge));
      wires.append(group);
      const mark = svgEl("g", {
        transform: `translate(${route.label.x} ${route.label.y})`,
        class: "mark",
      });
      const label = svgEl("text", { y: -14, class: "wirelabel" });
      const cross = svgEl("path", {
        d: "M-9,-9 L9,9 M9,-9 L-9,9",
        class: "cross",
      });
      const fire = svgEl("g", {
        class: "flame",
        transform: "translate(-13,-43) scale(1.2)",
      });
      fire.append(
        svgEl("path", {
          d: "M15 1C20 12 11 13 18 20C21 17 23 14 23 10C35 25 27 35 16 35C2 35 -1 23 6 15C5 21 9 23 11 21C6 11 16 9 15 1Z",
          fill: "#dc582a",
          stroke: "#823d25",
          "stroke-width": 1.5,
        }),
        svgEl("path", {
          d: "M16 20Q26 30 16 33Q8 33 12 26Q15 27 16 20Z",
          fill: "#ffe7a0",
        }),
      );
      mark.append(cross, fire, label);
      marks.append(mark);
      this.edgeEls.set(edge.edge_id, {
        edge,
        group,
        line,
        title,
        label,
        cross,
        fire,
      });
    }
    for (const n of data.nodes) {
      const g = svgEl("g", {
        "data-node": n.node_id,
        transform: `translate(${n.x} ${n.y})`,
        tabindex: 0,
        role: "button",
        "aria-label": `${n.node_id}, ${n.device_name}, ${n.area}`,
      });
      const title = svgEl("title");
      const shape =
        n.node_id === data.center
          ? svgEl("rect", { x: -37, y: -28, width: 74, height: 56, rx: 9 })
          : svgEl("ellipse", { rx: 34, ry: 26 });
      const txt = svgEl("text");
      txt.textContent = n.node_id;
      g.append(title, shape, txt);
      devices.append(g);
      g.onclick = () => onSelect("node", n);
      g.onkeydown = (e) => {
        if (["Enter", " "].includes(e.key)) {
          e.preventDefault();
          onSelect("node", n);
        }
      };
      this.nodeEls.set(n.node_id, { n, g, title });
    }
    container.append(this.svg);
    this.setupPan();
    this.svg.addEventListener("wheel", (event) => {
      if (!event.ctrlKey || event.deltaY === 0) return;
      event.preventDefault();
      this.zoom(event.deltaY < 0 ? "in" : "out");
    }, {passive: false});
    this.showID = false;
    this.showWeight = false;
    this.reset();
  }

  reset() {
    this.selected = new Set();
    this.failed = new Set();
    this.offline = new Set();
    this.activeFires = new Set();
    this.replaced = new Set();
    this.side = new Set();
    this.focus = null;
    this.current = null;
    this.phase = "";
    this.render();
  }

  setBox(box, notify = true) {
    this.box = [...box];
    this.svg.setAttribute("viewBox", box.join(" "));
    if (notify) this.onMove(box);
  }

  zoom(action) {
    if (action === "fit") {
      this.setBox(fitBox);
      return;
    }
    const factor = action === "in" ? 0.8 : 1.25;
    const [x, y, w, h] = this.box;
    if (w * factor < 220 || w * factor > 2800) return;
    this.setBox([
      x + (w * (1 - factor)) / 2,
      y + (h * (1 - factor)) / 2,
      w * factor,
      h * factor,
    ]);
  }

  setupPan() {
    let origin = null,
      dragged = false;
    this.svg.addEventListener("pointerdown", (e) => {
      if (e.button !== 0) return;
      origin = { x: e.clientX, y: e.clientY, box: [...this.box] };
      dragged = false;
    });
    this.svg.addEventListener("pointermove", (e) => {
      if (!origin || !e.buttons) return;
      const dx = e.clientX - origin.x,
        dy = e.clientY - origin.y;
      if (Math.hypot(dx, dy) < 3 && !dragged) return;
      dragged = true;
      this.svg.setPointerCapture(e.pointerId);
      const r = this.svg.getBoundingClientRect(),
        scale = Math.max(origin.box[2] / r.width, origin.box[3] / r.height);
      this.setBox([
        origin.box[0] - dx * scale,
        origin.box[1] - dy * scale,
        ...origin.box.slice(2),
      ]);
    });
    this.svg.addEventListener("pointerup", () => (origin = null));
    this.svg.addEventListener("pointercancel", () => (origin = null));
    this.svg.addEventListener(
      "click",
      (e) => {
        if (dragged) {
          e.stopPropagation();
          dragged = false;
        }
      },
      true,
    );
  }

  step(event) {
    const m = event.mutations,
      kind = event.event_type;
    this.current = m.edge_id;
    this.phase = kind;
    if (kind === "INITIALIZE") this.selected.clear();
    if (kind === "EDGE_REMOVED") {
      this.selected.delete(m.edge_id);
      this.failed.add(m.edge_id);
    }
    if (kind === "EDGE_ADDED" || kind === "REPLACEMENT")
      this.selected.add(m.edge_id);
    if (kind === "REPLACEMENT") {
      this.replaced.add(m.edge_id);
      this.side.clear();
    }
    if (kind === "CUT") this.side = new Set(m.side);
    if (kind === "FINISH" || kind === "NO_REPLACEMENT") this.side.clear();
    this.render();
  }

  drawCableRoute() {
    const e = this.edgeEls.get(this.focus)?.edge,
      c = this.data.calibration;
    if (!this.showRoute || !e || !c) {
      this.highlightRoute.removeAttribute("d");
      return;
    }
    const a = this.nodeMap.get(e.source),
      b = this.nodeMap.get(e.target);
    const y1 = c.corridor_y_px[a.floor_number],
      y2 = c.corridor_y_px[b.floor_number];
    const points = [
      [a.x, a.y],
      [a.x, y1],
    ];
    if (a.floor_number !== b.floor_number)
      points.push([c.riser_x_px, y1], [c.riser_x_px, y2]);
    points.push([b.x, y2], [b.x, b.y]);
    this.highlightRoute.setAttribute(
      "d",
      "M" + points.map((p) => p.join(",")).join(" L"),
    );
  }

  render() {
    this.drawCableRoute();
    for (const [id, el] of this.edgeEls) {
      const broken = this.failed.has(id),
        chosen = this.selected.has(id),
        active = id === this.current;
      const status = broken ? "Rusak" : chosen ? "MST / MSF" : "Kandidat";
      const focus = this.focus === id;
      const css = [
        "wire",
        chosen ? "chosen" : "",
        broken ? "broken" : "",
        this.replaced.has(id) && chosen ? "replacement" : "",
        active && this.phase === "EVALUATE" ? "checking" : "",
        active && this.phase === "CYCLE_REJECTED" ? "rejected" : "",
        focus ? "focus" : "",
      ];
      el.group.setAttribute("class", css.join(" "));
      el.title.textContent = `${id} · ${el.edge.source} – ${el.edge.target} · ${meters(el.edge.weight_cm)} m · ${status}`;
      el.cross.style.display = broken ? "" : "none";
      el.fire.style.display = this.activeFires.has(id) ? "" : "none";
      el.label.textContent = [
        this.showID || focus ? id : "",
        this.showWeight || focus ? meters(el.edge.weight_cm) + " m" : "",
      ]
        .filter(Boolean)
        .join(" · ");
    }
    for (const [id, { n, g, title }] of this.nodeEls) {
      const offline = this.offline.has(id);
      g.setAttribute(
        "class",
        [
          "device",
          id === this.data.center ? "panel-node" : "",
          offline ? "offline" : "",
          this.side.has(id) ? "cut-side" : "",
          id === this.focus ? "focus" : "",
        ].join(" "),
      );
      title.textContent = `${id} · ${n.device_name}\n${n.floor} · ${n.area}\n${offline ? "Terputus dari" : "Terhubung ke"} ${this.data.center}`;
    }
  }
}
