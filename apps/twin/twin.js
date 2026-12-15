/* Phase 06 web Digital Twin. Draws the registered SUMO geometry in 3D and moves vehicles from real
   vehicle_snapshot events: live over WebSocket while a run is RUNNING, otherwise from the verified
   recorded replay. Signals use real signal_state strings; edges use traffic_classification. Nothing
   here is invented: a missing stream leaves its layer empty and says why. */
import * as T from "../vendor/three/three-twin.js";

const API = window.HCMCLive;
const $ = id => document.getElementById(id);
const esc = t => String(t ?? "—").replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
const fmt = (v, d = 0) => v == null ? "—" : Number(v).toLocaleString("vi-VN", {maximumFractionDigits: d});
const css = name => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
const COLORS = {
  free: css("--color-traffic-free-hex") || "#2e9e5b", slow: css("--color-traffic-slow-hex") || "#d99a1e",
  congested: css("--color-traffic-congested-hex") || "#d64545", none: "#5b6b86",
  G: "#2fd06f", y: "#ffc83d", r: "#ff4d4d", forecast: css("--color-brand-ai") || "#7B3FF2"
};
const LABEL_KEY = {CLEAR: "free", SLOW: "slow", CONGESTED: "congested"};
const GAP_S = 90;            // never interpolate across a longer gap
const PAGE = 100, MAX_PAGES = 60, THROTTLE_MS = 260;  // backend allows 240 requests per minute
const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;

const S = {run: null, network: null, mode: "mirror", live: false, stop: null, t: 0, tMin: 0, tMax: 0, playing: false, speed: 10,
  tracks: new Map(), loose: new Map(), looseT: [], signals: new Map(), cls: new Map(), forecast: new Map(), counts: {}, center: [0, 0], edges: new Map()};

/* ---------- three.js scene ---------- */
const canvas = $("scene");
let renderer;
try { renderer = new T.WebGLRenderer({canvas, antialias: true}); } catch { renderer = null; }
const scene = new T.Scene();
scene.background = new T.Color("#0a1530");
const camera = new T.PerspectiveCamera(45, 1, 1, 20000);
const controls = renderer ? new T.OrbitControls(camera, canvas) : null;
if (controls) { controls.enableDamping = !reduced; controls.maxPolarAngle = Math.PI * 0.48; }
scene.add(new T.HemisphereLight("#cfe0ff", "#0a1530", 1.6));
const sun = new T.DirectionalLight("#ffffff", 1.4); sun.position.set(400, 900, 300); scene.add(sun);
const world = new T.Group(); scene.add(world);
let roads = null, vehicles = null, signalMesh = null, bars = null, homeView = null;
const dummy = new T.Object3D(), tmpColor = new T.Color();

function resize() {
  const r = canvas.parentElement.getBoundingClientRect();
  renderer?.setSize(r.width, r.height, false);
  camera.aspect = r.width / Math.max(1, r.height); camera.updateProjectionMatrix();
}
addEventListener("resize", resize);

const toScene = (x, y) => [x - S.center[0], -(y - S.center[1])];

/* Lane ribbons merged into one mesh; per-edge vertex ranges let classification recolour cheaply. */
function buildRoads(lanes, junctions) {
  world.clear();
  const xs = lanes.features.flatMap(f => f.geometry.coordinates.map(p => p[0]));
  const ys = lanes.features.flatMap(f => f.geometry.coordinates.map(p => p[1]));
  S.center = [(Math.min(...xs) + Math.max(...xs)) / 2, (Math.min(...ys) + Math.max(...ys)) / 2];
  const span = Math.max(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys), 100);
  const pos = [], col = [], half = 1.6;
  S.edges.clear();
  for (const f of lanes.features) {
    const edge = f.properties.edge_id, pts = f.geometry.coordinates.map(p => toScene(p[0], p[1]));
    const start = pos.length / 3;
    for (let i = 0; i < pts.length - 1; i++) {
      const [ax, az] = pts[i], [bx, bz] = pts[i + 1];
      const dx = bx - ax, dz = bz - az, len = Math.hypot(dx, dz) || 1, nx = -dz / len * half, nz = dx / len * half;
      pos.push(ax + nx, 0, az + nz, ax - nx, 0, az - nz, bx + nx, 0, bz + nz, bx + nx, 0, bz + nz, ax - nx, 0, az - nz, bx - nx, 0, bz - nz);
    }
    const range = S.edges.get(edge) || [];
    range.push([start, pos.length / 3]);
    S.edges.set(edge, range);
  }
  tmpColor.set(COLORS.none);
  for (let i = 0; i < pos.length / 3; i++) col.push(tmpColor.r, tmpColor.g, tmpColor.b);
  const g = new T.BufferGeometry();
  g.setAttribute("position", new T.Float32BufferAttribute(pos, 3));
  g.setAttribute("color", new T.Float32BufferAttribute(col, 3));
  roads = new T.Mesh(g, new T.MeshBasicMaterial({vertexColors: true, side: T.DoubleSide}));
  world.add(roads);
  const ground = new T.Mesh(new T.PlaneGeometry(span * 1.4, span * 1.4), new T.MeshLambertMaterial({color: "#13213f"}));
  ground.rotation.x = -Math.PI / 2; ground.position.y = -0.2; world.add(ground);

  const ids = junctions.features.map(f => f.id);
  S.junctionPos = new Map(junctions.features.map(f => [f.id, toScene(...f.geometry.coordinates)]));
  const k = S.scale = Math.min(8, Math.max(1.5, span / 250));  // keep vehicles visible on large networks
  const pads = new T.InstancedMesh(new T.CylinderGeometry(7, 7, 0.3, 20), new T.MeshBasicMaterial({color: COLORS.none}), Math.max(1, ids.length));
  ids.forEach((id, i) => { const [x, z] = S.junctionPos.get(id); dummy.position.set(x, 0, z); dummy.rotation.set(0, 0, 0); dummy.updateMatrix(); pads.setMatrixAt(i, dummy.matrix); });
  world.add(pads);
  signalMesh = new T.InstancedMesh(new T.CylinderGeometry(2.2 * k, 2.2 * k, 7 * k, 12), new T.MeshLambertMaterial(), Math.max(1, ids.length));
  signalMesh.count = 0; world.add(signalMesh);
  vehicles = new T.InstancedMesh(new T.BoxGeometry(4.4 * k, 1.6 * k, 1.9 * k), new T.MeshLambertMaterial(), 4000);
  vehicles.instanceMatrix.setUsage(T.DynamicDrawUsage); vehicles.count = 0; world.add(vehicles);
  bars = new T.InstancedMesh(new T.BoxGeometry(2.4, 1, 2.4), new T.MeshLambertMaterial({color: COLORS.forecast}), Math.max(1, S.edges.size));
  bars.count = 0; world.add(bars);
  S.edgeMid = new Map(lanes.features.map(f => { const c = f.geometry.coordinates, m = c[Math.floor(c.length / 2)]; return [f.properties.edge_id, toScene(m[0], m[1])]; }));
  homeView = {pos: new T.Vector3(span * 0.15, span * 0.75, span * 0.75), target: new T.Vector3(0, 0, 0)};
  resetCamera();
}

function resetCamera() {
  if (!homeView) return;
  camera.position.copy(homeView.pos); controls?.target.copy(homeView.target); controls?.update();
}

/* ---------- data ---------- */
function addEvent(e) {
  const p = e.payload || {}, t = e.sim_time_s;
  S.counts[e.kind] = (S.counts[e.kind] || 0) + 1;
  if (t != null) { S.tMin = Math.min(S.tMin, t); S.tMax = Math.max(S.tMax, t); }
  if (e.kind === "vehicle_snapshot" && p.x_m != null) {
    const pt = {t, x: p.x_m, y: p.y_m, h: p.heading_deg, v: p.speed_mps, c: p.vehicle_class};
    if (p.entity_id) {
      const list = S.tracks.get(p.entity_id) || []; list.push(pt); S.tracks.set(p.entity_id, list);
    } else {
      // anonymous samples (e.g. the synthetic fixture) cannot be linked across frames: draw per frame only
      if (!S.loose.has(t)) { S.loose.set(t, []); S.looseT.push(t); }
      S.loose.get(t).push(pt);
    }
  } else if (e.kind === "signal_state") {
    const list = S.signals.get(p.signal_id) || []; list.push({t, s: p.actual_state}); S.signals.set(p.signal_id, list);
  } else if (e.kind === "traffic_classification") {
    const list = S.cls.get(p.edge_id) || []; list.push({t, k: LABEL_KEY[p.label] || "none"}); S.cls.set(p.edge_id, list);
  } else if (e.kind === "forecast_prediction" && p.supported !== false) {
    const list = S.forecast.get(p.edge_id) || []; list.push({t: p.target_s ?? t, v: p.speed_mps, h: p.horizon_s}); S.forecast.set(p.edge_id, list);
  }
}

const sleep = ms => new Promise(r => setTimeout(r, ms));
async function loadKind(kind, label) {
  let after = 0;
  for (let i = 0; i < MAX_PAGES; i++) {
    $("overlay").textContent = "Đang đọc " + label + " (trang " + (i + 1) + ")…";
    const page = await API.get("/v1/runs/" + encodeURIComponent(S.run) + "/replay?kind=" + kind + "&limit=" + PAGE + "&after=" + after);
    (page.events || []).forEach(addEvent);
    // kind filters scan a bounded window per call: an empty or short page is not the end
    if (page.next_after == null || page.next_after <= after) return false;
    after = page.next_after;
    await sleep(THROTTLE_MS);
  }
  return true;
}

function lastAt(list, t) {
  if (!list?.length) return null;
  let lo = 0, hi = list.length - 1, best = null;
  while (lo <= hi) { const m = (lo + hi) >> 1; if (list[m].t <= t) { best = list[m]; lo = m + 1; } else hi = m - 1; }
  return best;
}

function sortAll() {
  S.looseT.sort((a, b) => a - b);
  for (const m of [S.tracks, S.signals, S.cls, S.forecast]) for (const l of m.values()) l.sort((a, b) => a.t - b.t);
}

/* ---------- per-frame update ---------- */
function vehicleColor(v) {
  if (v.c === "bus") return "#3aa0ff";
  if (v.c === "ambulance" || v.c === "emergency") return "#ffffff";
  return v.v != null && v.v <= 0.1 ? COLORS.congested : "#e8eefc";
}

function updateVehicles() {
  let n = 0;
  for (const list of S.tracks.values()) {
    if (S.t < list[0].t || S.t > list[list.length - 1].t) continue;
    let i = 0; while (i < list.length - 1 && list[i + 1].t <= S.t) i++;
    const a = list[i], b = list[i + 1];
    let x = a.x, y = a.y;
    if (b && b.t - a.t <= GAP_S && b.t > a.t) { const k = (S.t - a.t) / (b.t - a.t); x += (b.x - a.x) * k; y += (b.y - a.y) * k; }
    else if (b && S.t > a.t + GAP_S) continue;
    const [sx, sz] = toScene(x, y);
    dummy.position.set(sx, 0.8 * S.scale, sz);
    dummy.rotation.set(0, a.h == null ? 0 : Math.PI / 2 - a.h * Math.PI / 180, 0);
    dummy.updateMatrix();
    vehicles.setMatrixAt(n, dummy.matrix);
    vehicles.setColorAt(n, tmpColor.set(vehicleColor(a)));
    if (++n >= 4000) break;
  }
  // unlinked samples: show the latest frame at or before t, never interpolated
  const lt = S.looseT;
  let lo = 0, hi = lt.length - 1, best = -1;
  while (lo <= hi) { const m = (lo + hi) >> 1; if (lt[m] <= S.t) { best = m; lo = m + 1; } else hi = m - 1; }
  if (best >= 0 && S.t - lt[best] <= GAP_S) {
    for (const a of S.loose.get(lt[best])) {
      if (n >= 4000) break;
      const [sx, sz] = toScene(a.x, a.y);
      dummy.position.set(sx, 0.8 * S.scale, sz);
      dummy.rotation.set(0, a.h == null ? 0 : Math.PI / 2 - a.h * Math.PI / 180, 0);
      dummy.updateMatrix();
      vehicles.setMatrixAt(n, dummy.matrix);
      vehicles.setColorAt(n, tmpColor.set(vehicleColor(a)));
      n++;
    }
  }
  vehicles.count = n;
  vehicles.instanceMatrix.needsUpdate = true;
  if (vehicles.instanceColor) vehicles.instanceColor.needsUpdate = true;
  return n;
}

function signalColor(state) {
  if (!state) return COLORS.none;
  if (/[Gg]/.test(state)) return COLORS.G;
  if (/[yY]/.test(state)) return COLORS.y;
  return COLORS.r;
}

function updateSignals() {
  let n = 0;
  for (const [id, list] of S.signals) {
    const pos = S.junctionPos?.get(id); if (!pos) continue;
    const st = lastAt(list, S.t);
    dummy.position.set(pos[0], 3.5 * S.scale, pos[1]); dummy.rotation.set(0, 0, 0); dummy.updateMatrix();
    signalMesh.setMatrixAt(n, dummy.matrix); signalMesh.setColorAt(n, tmpColor.set(signalColor(st?.s)));
    n++;
  }
  signalMesh.count = n; signalMesh.instanceMatrix.needsUpdate = true;
  if (signalMesh.instanceColor) signalMesh.instanceColor.needsUpdate = true;
  return n;
}

let lastEdgeT = null;
function updateEdges() {
  if (lastEdgeT != null && Math.abs(S.t - lastEdgeT) < 5) return;
  lastEdgeT = S.t;
  const attr = roads.geometry.getAttribute("color");
  let colored = 0;
  for (const [edge, ranges] of S.edges) {
    const c = S.mode === "mirror" ? lastAt(S.cls.get(edge), S.t) : null;
    if (c) colored++;
    tmpColor.set(COLORS[c?.k || "none"]);
    for (const [a, b] of ranges) for (let i = a; i < b; i++) attr.setXYZ(i, tmpColor.r, tmpColor.g, tmpColor.b);
  }
  attr.needsUpdate = true;
  let n = 0;
  if (S.mode === "forecast") {
    for (const [edge, list] of S.forecast) {
      const f = lastAt(list, S.t), mid = S.edgeMid.get(edge);
      if (!f || !mid) continue;
      const h = Math.max(0.5, f.v * 2);
      dummy.position.set(mid[0], h / 2, mid[1]); dummy.rotation.set(0, 0, 0); dummy.scale.set(1, h, 1); dummy.updateMatrix();
      bars.setMatrixAt(n++, dummy.matrix);
    }
    dummy.scale.set(1, 1, 1);
  }
  bars.count = n; bars.instanceMatrix.needsUpdate = true;
  S.colored = colored; S.bars = n;
}

function facts(nVeh, nSig) {
  const rows = [
    ["Bản ghi", S.run], ["Mạng", S.network], ["Nguồn", S.live ? "LIVE SIMULATION (WebSocket)" : "RECORDED REPLAY (checksum đã kiểm)"],
    ["Thời gian mô phỏng", fmt(S.t) + " / " + fmt(S.tMax) + " s"], ["Phương tiện đang hiện", nVeh + " / " + (S.tracks.size ? S.tracks.size + " đã thấy" : S.looseT.length + " khung ẩn danh")],
    ["Đèn có trạng thái", nSig], [S.mode === "forecast" ? "Cột dự báo (tốc độ ×2 m)" : "Đoạn có phân loại", S.mode === "forecast" ? S.bars : S.colored],
    ["Sự kiện đã nạp", Object.entries(S.counts).map(([k, v]) => k + " " + v).join(" · ") || "—"]
  ];
  $("facts").innerHTML = rows.map(([k, v]) => "<dt>" + k + "</dt><dd class='mono'>" + esc(v) + "</dd>").join("");
}

let lastFrame = performance.now(), lastFacts = 0;
function frame(now) {
  const dt = Math.min(0.25, (now - lastFrame) / 1000); lastFrame = now;
  if (S.playing && !S.live) {
    S.t += dt * S.speed;
    if (S.t >= S.tMax) { S.t = S.tMax; setPlaying(false); }
  }
  if (S.live) S.t = S.tMax;
  if (roads) {
    const nVeh = updateVehicles(), nSig = updateSignals(); updateEdges();
    if (now - lastFacts > 400) { facts(nVeh, nSig); lastFacts = now; $("time").max = String(S.tMax); $("time").min = String(S.tMin); $("time").value = String(Math.round(S.t)); $("clock").textContent = "t = " + fmt(S.t) + " s"; }
  }
  controls?.update();
  renderer?.render(scene, camera);
  requestAnimationFrame(frame);
}

function setPlaying(on) {
  S.playing = on; $("play").setAttribute("aria-pressed", String(on)); $("play").textContent = on ? "❚❚ Tạm dừng" : "▶ Phát";
}

function source(label, text) { const el = $("src"); el.dataset.src = label; el.textContent = text || label; }

/* ---------- loading a run ---------- */
async function open(runId) {
  S.stop?.(); S.stop = null;
  Object.assign(S, {run: runId, tracks: new Map(), loose: new Map(), looseT: [], signals: new Map(), cls: new Map(), forecast: new Map(), counts: {}, t: 0, tMin: Infinity, tMax: 0, live: false});
  lastEdgeT = null; setPlaying(false);
  history.replaceState(null, "", "?run=" + encodeURIComponent(runId));
  $("overlay").hidden = false;
  try {
    const run = await API.run(runId);
    S.network = run.network_id;
    $("overlay").textContent = "Đang tải hình học mạng " + S.network + "…";
    const [lanes, junctions] = await Promise.all([API.map(S.network, "lanes"), API.map(S.network, "junctions")]);
    buildRoads(lanes, junctions);
    $("note").textContent = "Tọa độ SUMO (mét cục bộ) · " + (lanes.attribution || "mạng tổng hợp") + " · nội suy vị trí chỉ giữa hai khung cùng xe, cách nhau ≤ " + GAP_S + " s.";
    if (!API.TERMINAL.has(run.state)) {
      S.live = true; S.tMin = 0;
      source("LIVE SIMULATION", "LIVE SIMULATION · " + run.state);
      S.stop = API.stream(runId, {onEvent: e => { addEvent(e); }, onState: st => {
        source(st.error ? "UNAVAILABLE" : "LIVE SIMULATION", (st.channel || "") + " · " + (st.state || st.error || ""));
        if (st.terminal) { S.live = false; sortAll(); refreshRuns(runId); }
      }});
      $("overlay").hidden = true;
      return;
    }
    const capped = [];
    for (const [kind, label] of [["vehicle_snapshot", "vị trí xe"], ["signal_state", "trạng thái đèn"], ["traffic_classification", "phân loại đoạn"], ["forecast_prediction", "dự báo"]]) {
      try { if (await loadKind(kind, label)) capped.push(kind); } catch (err) { if (err.status !== 422) throw err; }
    }
    sortAll();
    if (!Number.isFinite(S.tMin)) S.tMin = 0;
    S.t = S.tMin;
    source("RECORDED REPLAY", "RECORDED REPLAY · " + run.state);
    $("overlay").hidden = S.tracks.size > 0 || S.looseT.length > 0 || S.signals.size > 0;
    if (S.looseT.length) $("note").textContent += " Bản ghi này có mẫu xe không có entity_id: vẽ theo từng khung, không nối, không nội suy.";
    if (!$("overlay").hidden) $("overlay").textContent = "Bản ghi không có vehicle_snapshot hay signal_state. Mạng vẫn hiển thị.";
    if (capped.length) $("note").textContent += " Đã dừng đọc sau " + MAX_PAGES + " trang với: " + capped.join(", ") + ".";
    if (!reduced) setPlaying(true);
  } catch (err) {
    source("UNAVAILABLE", err.code || err.message);
    $("overlay").hidden = false;
    $("overlay").textContent = "Không mở được bản ghi: " + (err.code || err.message);
  }
}

async function refreshRuns(select) {
  const runs = await API.runs(30);
  const done = runs.filter(r => r.state !== "FAILED" && r.state !== "BLOCKED");
  $("run").innerHTML = done.map(r => '<option value="' + esc(r.run_id) + '">' + esc(r.scenario_id + " · " + r.network_id + " · " + r.state + " · " + r.run_id.slice(0, 10)) + "</option>").join("");
  if (select) $("run").value = select;
  return done;
}

async function init() {
  if (!renderer) { $("overlay").textContent = "Trình duyệt không hỗ trợ WebGL. Dùng bản đồ 2D ở Dashboard D1."; source("UNAVAILABLE", "WebGL UNAVAILABLE"); return; }
  resize(); requestAnimationFrame(frame);
  if (!(await API.online())) { $("overlay").textContent = "Mở trang qua backend (http://127.0.0.1:8000/ui/twin/) để xem dữ liệu SUMO thật."; return; }
  const runs = await refreshRuns();
  const wanted = new URLSearchParams(location.search).get("run");
  const first = wanted || runs.find(r => r.state === "COMPLETED")?.run_id || runs[0]?.run_id;
  if (!first) { $("overlay").textContent = "Chưa có bản ghi. Chạy một kịch bản SUMO ở Dashboard trước."; return; }
  $("run").value = first;
  await open(first);
}

$("run").addEventListener("change", e => open(e.target.value));
$("play").addEventListener("click", () => { if (S.t >= S.tMax) S.t = S.tMin; setPlaying(!S.playing); });
$("speed").addEventListener("change", e => { S.speed = Number(e.target.value); });
$("time").addEventListener("input", e => { S.t = Number(e.target.value); lastEdgeT = null; });
$("reset-cam").addEventListener("click", resetCamera);
document.querySelector(".segmented").addEventListener("click", e => {
  const b = e.target.closest("button"); if (!b) return;
  document.querySelectorAll(".segmented button").forEach(x => x.setAttribute("aria-pressed", String(x === b)));
  S.mode = b.dataset.mode; lastEdgeT = null;
});
window.__twin = S;  // read-only inspection hook for tests
init();
