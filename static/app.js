import { GraphView, makeRoutes } from "/visualizer/graph.js";

const $ = (s) => document.querySelector(s);
const names = ["kruskal", "dynamic_mst"];
const titles = { kruskal: "Kruskal", dynamic_mst: "Dynamic MST" };
const format = (n, places = 2) =>
  n == null
    ? "—"
    : n.toLocaleString("id-ID", {
        minimumFractionDigits: places,
        maximumFractionDigits: places,
      });
const esc = (v) =>
  String(v ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const graphs = {},
  cards = {},
  summaries = {};
let graph,
  lookup,
  session = null,
  report = null,
  history = [],
  busy = false,
  pending = false,
  timer = null;
let position = {},
  mode = "both";
const alarm = $("#alarm");
const hint = (msg, error = false) => {
  $("#hint").textContent = msg;
  $("#hint").className = error ? "error" : "";
};
const ids = () =>
  $("#edge")
    .value.trim()
    .toUpperCase()
    .split(/[,\s]+/)
    .filter(Boolean);
function controls() {
  $("#build").disabled = !graph || !!session || busy;
  $("#reset").disabled = !graph || busy;
  $("#burn").disabled = busy || pending || !graph;
  $("#edge").disabled = busy || pending;
  $("#play").disabled = !pending || timer !== null;
  $("#pause").disabled = !pending || timer === null;
  $("#skip").disabled = !pending;
  $("#csv").disabled = $("#json").disabled = !history.length;
}
function setMode(value) {
  mode = value;
  document
    .querySelectorAll("[data-view]")
    .forEach((b) =>
      b.setAttribute("aria-pressed", String(b.dataset.view === mode)),
    );
  for (const id of ["graphs", "results"])
    $("#" + id).classList.toggle("single", mode !== "both");
  const stacked = mode === "both" && $("#stack").checked;
  $("#graphs").classList.toggle("stacked", stacked);
  $("#stack").disabled = mode !== "both";
  for (const n of names) {
    if (cards[n])
      cards[n].hidden = summaries[n].hidden = mode !== "both" && mode !== n;
  }
}
function mute() {
  alarm.pause();
  alarm.currentTime = 0;
}
function sound() {
  if (
    !pending ||
    timer === null ||
    !report?.newly_failed.length ||
    !$("#audio").checked
  ) {
    mute();
    return;
  }
  alarm.volume = Number($("#volume").value) / 100;
  if (alarm.paused)
    alarm.play().catch((e) => {
      if (e.name !== "AbortError")
        hint("Audio belum diizinkan browser. Aktifkan lewat Opsi.", true);
    });
}
function stop() {
  if (timer !== null) clearTimeout(timer);
  timer = null;
  mute();
  document.body.classList.add("paused");
}
function shared(r) {
  const items = [
    ["Iterasi", r?.iteration ?? 0],
    ["Baru diputus", r?.newly_failed.join(", ") || "—"],
    ["Perangkat", graph.nodes.length],
    ["Kabel tersedia", r?.active_edge_count ?? graph.edges.length],
    ["Kabel rusak", r?.failed_edge_ids.length ?? 0],
    [
      "Akses N01",
      `${r?.center_reachable_count ?? graph.nodes.length}/${graph.nodes.length}`,
    ],
    ["Komponen", r?.component_count ?? 1],
  ];
  $("#shared").innerHTML = items
    .map(
      ([k, v]) =>
        `<div><small>${esc(k)}</small><strong>${esc(v)}</strong></div>`,
    )
    .join("");
}
function metrics(name, r) {
  const box = summaries[name],
    s = r?.results[name];
  box.querySelector(".badge").textContent = s ? r.solution : "Belum dibangun";
  const numbers = [
    ["Panjang kabel aktif", s ? format(s.total_m) + " m" : "—"],
    ["Waktu komputasi", s ? format(s.computation_ms, 4) + " ms" : "—"],
    ["Kabel terpilih", s?.selected_edge_count ?? "—"],
  ];
  box.querySelector(".numbers").innerHTML = numbers
    .map(([k, v]) => `<div class="item"><small>${k}</small><b>${v}</b></div>`)
    .join("");
  const detail = box.querySelector(".resultdetail");
  detail.hidden = !s;
  detail.textContent = s
    ? `Kabel terpilih: ${s.selected_edge_ids.join(", ") || "∅"}.`
    : "";
}
function progress(name, step, total) {
  const bar = cards[name].querySelector("progress");
  bar.max = total || 1;
  bar.value = step;
  bar.hidden = step >= total;
}

function end() {
  if (!pending) return;
  stop();
  pending = false;
  for (const n of names) {
    const v = graphs[n],
      s = report.results[n];
    v.activeFires.clear();
    v.current = null;
    v.phase = "";
    v.side.clear();
    v.selected = new Set(s.selected_edge_ids);
    v.failed = new Set(report.failed_edge_ids);
    v.replaced = new Set(s.replacements.map((x) => x.replacement));
    v.offline = new Set(report.unreachable_nodes);
    v.render();
    progress(n, s.trace.length, s.trace.length);
    metrics(n, report);
  }
  shared(report);
  history.push(report);
  renderHistory();
  fillList();
  controls();
  hint(
    report.connected
      ? `MST optimal · ${report.center_reachable_count} perangkat terhubung ke N01.`
      : `MSF optimal · ${report.component_count} komponen. ${report.unreachable_nodes.length} perangkat terputus dari N01.`,
  );
}
function play() {
  if (!pending) return;
  stop();
  function tick() {
    for (const n of names) {
      const steps = report.results[n].trace;
      if (position[n] >= steps.length) continue;
      const e = steps[position[n]++];
      graphs[n].step(e);
      progress(n, position[n], steps.length);
    }
    if (names.every((n) => position[n] >= report.results[n].trace.length)) {
      end();
      return;
    }
    timer = setTimeout(tick, Number($("#speed").value));
  }
  document.body.classList.remove("paused");
  timer = setTimeout(tick, 0);
  sound();
  controls();
}
function begin(next, previous) {
  report = next;
  pending = true;
  position = { kruskal: 0, dynamic_mst: 0 };
  for (const n of names) {
    const v = graphs[n];
    v.reset();
    v.failed = new Set(
      n === "kruskal"
        ? next.failed_edge_ids
        : (previous?.failed_edge_ids ?? []),
    );
    v.selected = new Set(
      n === "dynamic_mst" ? (previous?.results[n].selected_edge_ids ?? []) : [],
    );
    v.offline = new Set(previous?.unreachable_nodes ?? []);
    v.activeFires = new Set(next.newly_failed);
    v.render();
    metrics(n, null);
    progress(n, 0, next.results[n].trace.length);
  }
  shared(next);
  $("#edge").value = "";
  hint("");
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
    end();
    return;
  }
  play();
}
async function api(url, payload) {
  const options = payload
    ? {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      }
    : {};
  const response = await fetch(url, options);
  const value = await response.json();
  if (!response.ok) throw Error(value.error || "Permintaan gagal.");
  return value;
}
async function command(action) {
  if (busy || pending) return;
  const edge_ids = ids();
  if (action === "fail") {
    if (!session) {
      hint("Bangun MST terlebih dahulu.", true);
      return;
    }
    if (!edge_ids.length) {
      hint("Isi ID kabel, misalnya R03 atau R51, R52.", true);
      return;
    }
    if (new Set(edge_ids).size !== edge_ids.length) {
      hint("Ada ID kabel duplikat.", true);
      return;
    }
    for (const id of edge_ids) {
      if (!lookup.has(id) || report.failed_edge_ids.includes(id)) {
        hint(
          !lookup.has(id)
            ? `ID ${id} tidak ditemukan.`
            : `Kabel ${id} sudah rusak.`,
          true,
        );
        return;
      }
    }
  }
  busy = true;
  controls();
  try {
    const value = await api("/api/compute", {
      action,
      session,
      iteration: report?.iteration,
      edge_ids,
    });
    session = value.session;
    begin(value.report, report);
  } catch (e) {
    stop();
    hint(e.message, true);
  } finally {
    busy = false;
    controls();
  }
}
async function reset() {
  if (busy) return;
  stop();
  busy = true;
  controls();
  try {
    if (session) await api("/api/compute", { action: "reset", session });
  } catch (e) {
    hint(e.message, true);
  } finally {
    session = report = null;
    pending = busy = false;
    history = [];
    $("#edge").value = "";
    for (const n of names) {
      graphs[n].reset();
      graphs[n].zoom("fit");
      metrics(n, null);
      progress(n, 0, 0);
    }
    renderHistory();
    fillList();
    shared(null);
    controls();
    hint("Graf kandidat siap. Bangun MST untuk memulai.");
  }
}
function select(kind, item) {
  if (!graph) return;
  const id = kind === "edge" ? item.edge_id : item.node_id;
  for (const v of Object.values(graphs)) {
    v.focus = id;
    v.render();
  }
  if (kind === "node") {
    const offline = report?.unreachable_nodes.includes(id);
    hint(
      `${id} · ${item.device_name} · ${item.area} · ${item.floor} · ${offline ? "terputus dari" : "terhubung ke"} N01`,
    );
    return;
  }
  if (!pending && !busy) {
    const current = ids().filter((x) => lookup.has(x));
    if (!current.includes(id)) current.push(id);
    $("#edge").value = current.join(", ");
  }
  hint(edgeInfo(item));
}
function edgeInfo(e) {
  const s = report?.failed_edge_ids.includes(e.edge_id)
    ? "rusak"
    : report?.results.kruskal.selected_edge_ids.includes(e.edge_id)
      ? report.solution
      : "kandidat";
  return `${e.edge_id} · ${e.source} – ${e.target} · ${format(e.weight_cm / 100)} m · ${s}`;
}
function fillList() {
  const list = $("#edges");
  list.replaceChildren();
  for (const e of graph.edges) {
    if (report?.failed_edge_ids.includes(e.edge_id)) continue;
    const option = document.createElement("option");
    option.value = e.edge_id;
    option.label = edgeInfo(e);
    list.append(option);
  }
}
function table(headers, rows) {
  return (
    "<table><thead><tr>" +
    headers.map((k) => "<th>" + esc(k) + "</th>").join("") +
    "</tr></thead><tbody>" +
    rows
      .map(
        (row) =>
          "<tr>" + row.map((c) => "<td>" + esc(c) + "</td>").join("") + "</tr>",
      )
      .join("") +
    "</tbody></table>"
  );
}
function renderHistory() {
  $("#history").innerHTML = history.length
    ? table(
        [
          "Iterasi",
          "Baru diputus",
          "Solusi",
          "Panjang (m)",
          "Akses N01",
          "Komponen",
        ],
        history.map((r) => [
          r.iteration,
          r.newly_failed.join(", ") || "—",
          r.solution,
          format(r.results.kruskal.total_m),
          `${r.center_reachable_count}/${r.node_count}`,
          r.component_count,
        ]),
      )
    : "<p>Belum ada iterasi selesai.</p>";
}
function download(kind) {
  const rows = history.flatMap((r) =>
    names.map((n) => {
      const s = r.results[n];
      return [
        r.case_id,
        n,
        r.iteration,
        r.newly_failed.join("|"),
        r.failed_edge_ids.join("|"),
        r.active_edge_count,
        s.selected_edge_count,
        s.total_m,
        s.computation_ms,
        s.operations.edge_checks,
        s.operations.vertices_visited,
        s.operations.union_attempts,
        r.component_count,
        r.center_reachable_count,
        r.solution,
        r.validation_passed,
        s.optimal,
        s.selected_edge_ids.join("|"),
      ];
    }),
  );
  const header = [
    "scenario_id",
    "algorithm",
    "iteration",
    "newly_failed",
    "failed",
    "active_edges",
    "selected_edges",
    "total_m",
    "computation_ms",
    "edge_checks",
    "vertices_visited",
    "union_attempts",
    "components",
    "panel_reach",
    "solution",
    "valid",
    "optimal",
    "edge_ids",
  ];
  const bytes =
    kind === "json"
      ? JSON.stringify(history, null, 2)
      : "\uFEFF" +
        [header, ...rows]
          .map((row) =>
            row
              .map((v) => '"' + String(v).replaceAll('"', '""') + '"')
              .join(","),
          )
          .join("\r\n");
  const url = URL.createObjectURL(
    new Blob([bytes], {
      type: kind === "json" ? "application/json" : "text/csv;charset=utf-8",
    }),
  );
  const a = document.createElement("a");
  a.href = url;
  a.download = "simulasi-mst." + kind;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
function makePanel(n, routes) {
  const card = document.createElement("section");
  card.className = "graphcard";
  card.dataset.algo = n;
  card.innerHTML = `
    <header class="paneltop">
      <h2>${titles[n]}</h2>
      <div class="map-tools" role="group" aria-label="Zoom ${titles[n]}">
        <button type="button" data-zoom="in" aria-label="Perbesar ${titles[n]}">+</button>
        <button type="button" data-zoom="out" aria-label="Perkecil ${titles[n]}">−</button>
        <button type="button" data-zoom="fit" aria-label="Fit denah ${titles[n]}" title="Tampilkan seluruh denah">Fit</button>
      </div>
    </header>
    <progress class="trace-progress" aria-label="Kemajuan ${titles[n]}" value="0" max="1" hidden></progress>
    <div class="map"></div>`;
  $("#graphs").append(card);
  cards[n] = card;
  graphs[n] = new GraphView(
    card.querySelector(".map"),
    graph,
    routes,
    select,
    (box) => {
      if ($("#sync").checked)
        for (const other of names)
          if (other !== n) graphs[other]?.setBox(box, false);
    },
  );
  for (const button of card.querySelectorAll("[data-zoom]")) {
    button.onclick = () => graphs[n].zoom(button.dataset.zoom);
  }
  const result = document.createElement("section");
  result.className = "result";
  result.innerHTML = `<div class="resulttop"><h2>Hasil ${titles[n]}</h2><span class="badge"></span></div><div class="numbers"></div><p class="resultdetail" hidden></p>`;
  $("#results").append(result);
  summaries[n] = result;
  metrics(n, null);
}
async function init() {
  try {
    graph = await api("/api/graph");
    lookup = new Map(graph.edges.map((e) => [e.edge_id, e]));
    const routes = makeRoutes(graph.nodes, graph.edges);
    for (const n of names) makePanel(n, routes);
    shared(null);
    fillList();
    renderHistory();
    setMode("both");
    controls();
    hint("Graf kandidat siap. Bangun MST untuk memulai.");
  } catch (e) {
    hint(e.message, true);
  }
}
$("#build").onclick = () => command("build");
$("#damage").onsubmit = (e) => {
  e.preventDefault();
  command("fail");
};
$("#reset").onclick = reset;
$("#skip").onclick = end;
$("#play").onclick = play;
$("#pause").onclick = () => {
  stop();
  controls();
  hint("Animasi dijeda. Tekan Play untuk melanjutkan.");
};
$("#edge").oninput = () => {
  const list = ids();
  if (list.length && list.every((i) => lookup?.has(i))) {
    hint(list.map((i) => edgeInfo(lookup.get(i))).join("  /  "));
    for (const v of Object.values(graphs)) {
      v.focus = list.at(-1);
      v.render();
    }
  }
};
$("#audio").onchange = sound;
$("#volume").oninput = () => {
  alarm.volume = Number($("#volume").value) / 100;
};
window.addEventListener("pagehide", stop);
document
  .querySelectorAll("[data-view]")
  .forEach((b) => (b.onclick = () => setMode(b.dataset.view)));
for (const id of ["ids", "weights", "route"])
  $("#" + id).onchange = () => {
    for (const v of Object.values(graphs)) {
      v.showID = $("#ids").checked;
      v.showWeight = $("#weights").checked;
      v.showRoute = $("#route").checked;
      v.render();
    }
  };
$("#csv").onclick = () => download("csv");
$("#json").onclick = () => download("json");
$("#stack").onchange = () => setMode(mode);

const opacitySlider = $("#plan-opacity");
function setPlanOpacity() {
  const percent = opacitySlider.valueAsNumber;
  $("#graphs").style.setProperty("--plan-opacity", String(percent / 100));
  $("#plan-level").textContent = percent + "%";
  opacitySlider.setAttribute("aria-valuetext", percent + "%");
}
opacitySlider.oninput = setPlanOpacity;
setPlanOpacity();

const menus = Array.from(document.querySelectorAll(".prefs, .layer-control"));
document.addEventListener("pointerdown", (e) => {
  for (const menu of menus) if (!menu.contains(e.target)) menu.open = false;
});
document.addEventListener("keydown", (e) => {
  if (e.key !== "Escape") return;
  for (const menu of menus) {
    if (menu.open) {
      menu.open = false;
      menu.querySelector("summary").focus();
    }
  }
});
init();
