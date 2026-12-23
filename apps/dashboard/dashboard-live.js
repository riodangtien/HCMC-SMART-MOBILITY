"use strict";
/* Live mode: when the page is served by the Phase 04 backend (/ui/dashboard/), panels read real
   SUMO runs (LIVE SIMULATION over WebSocket) or verified recordings (RECORDED REPLAY).
   Every empty or blocked source shows the backend's own reason code. Uses helpers from dashboard.js. */
const API = window.HCMCLive;
const LIVE = window.LIVE = {active:false, runId:null, mode:null, network:null, geo:{}, stop:null, info:null, s:null};
const LABEL_KEY = {CLEAR:"free", SLOW:"slow", CONGESTED:"congested"};
const CATEGORY = {congestion:"Ùn tắc", minor_crash:"Va chạm nhẹ", flooding:"Ngập", signal_fault:"Đèn hỏng", obstruction:"Chắn đường", other:"Khác"};
const DASH = {free:"", slow:"15 10", congested:"5 5", stopped:"1 9"};

function freshState() {
  return {cls:new Map(), veh:new Map(), signals:new Map(), decisions:[], safety:[], kpi:null, dpla:new Map(), lanes:new Map(), laneLog:[],
    status:null, simTime:null, counts:{}, forecasts:new Map(), routing:[], departures:[], fairness:[]};
}
// keep every state change (and warning start) so a recorded run shows its activation history, not only its end
function logLane(s, kind, prev, p, t) {
  const warnStart = p.warning_remaining_s != null && prev?.warning_remaining_s == null;
  if (prev && prev.state === p.state && !warnStart) return;
  s.laneLog.push({t, kind, lane: p.lane_id, from: prev ? prev.state : null, to: p.state, warn: p.warning_remaining_s});
  if (s.laneLog.length > 200) s.laneLog.shift();
}
function reduce(e) {
  const s = LIVE.s, p = e.payload || {};
  s.counts[e.kind] = (s.counts[e.kind] || 0) + 1;
  if (e.sim_time_s != null) s.simTime = e.sim_time_s;
  switch (e.kind) {
    case "traffic_classification": s.cls.set(p.edge_id, p); break;
    case "vehicle_snapshot": s.veh.set(p.entity_id, {...p, t:e.sim_time_s}); if (s.veh.size > 400) s.veh.delete(s.veh.keys().next().value); break;
    case "signal_state": s.signals.set(p.signal_id, {...p, t:e.sim_time_s}); break;
    case "controller_decision": s.decisions.unshift({...p, t:e.sim_time_s}); s.decisions.length = Math.min(s.decisions.length, 40); break;
    case "safety_event": s.safety.unshift({...p, t:e.sim_time_s, q:e.data_quality}); s.safety.length = Math.min(s.safety.length, 40); break;
    case "kpi_summary": s.kpi = p; break;
    case "dpla_state": logLane(s, "dpla_state", s.dpla.get(p.lane_id), p, e.sim_time_s); s.dpla.set(p.lane_id, {...p, t:e.sim_time_s}); break;
    case "lane_snapshot": logLane(s, "lane_snapshot", s.lanes.get(p.lane_id), p, e.sim_time_s); s.lanes.set(p.lane_id, {...p, t:e.sim_time_s}); break;
    case "simulation_status": s.status = p; break;
    case "forecast_prediction": s.forecasts.set(p.edge_id, p); break;
    case "routing_recommendation": s.routing.unshift(p); s.routing.length = Math.min(s.routing.length, 20); break;
    case "departure_recommendation": s.departures.unshift(p); s.departures.length = Math.min(s.departures.length, 20); break;
    case "fairness_metric": s.fairness.push(p); break;
  }
}

const fmt = (v, d = 1) => v == null ? "—" : Number(v).toLocaleString("vi-VN", {maximumFractionDigits:d});
const esc = t => String(t ?? "—").replace(/[&<>"]/g, c => ({"&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;"}[c]));
const modeTag = () => srcTag(LIVE.mode, LIVE.mode);
const empty = (title, reason) => '<div class="state-box"><b>' + title + "</b><span class='mono'>" + esc(reason) + "</span></div>";

function liveMap({focusJunctions = false, label = "Bản đồ mạng SUMO"} = {}) {
  const geo = LIVE.geo[LIVE.network];
  if (!geo) return empty("Chưa tải được hình học mạng", LIVE.geoError || "NETWORK_GEOMETRY_UNAVAILABLE");
  const {to} = API.project(geo);
  const s = LIVE.s;
  const roads = geo.features.map(f => {
    const pts = f.geometry.coordinates.map(to).map(([x, y]) => x.toFixed(1) + "," + y.toFixed(1)).join(" ");
    const c = s.cls.get(f.properties.edge_id || f.id);
    const key = c ? LABEL_KEY[c.label] : null;
    return '<polyline points="' + pts + '" class="road-base"/>' + (key ? '<polyline points="' + pts + '" class="road" stroke="var(--color-traffic-' + key + '-hex)" stroke-dasharray="' + DASH[key] + '"><title>' + esc(f.id) + " · " + c.label + " · tỷ lệ tốc độ " + fmt(c.speed_ratio, 2) + "</title></polyline>" : "");
  }).join("");
  const latest = Math.max(0, ...[...s.veh.values()].map(v => v.t ?? 0));
  const cars = [...s.veh.values()].filter(v => v.t == null || latest - v.t <= 60).map(v => {
    const [x, y] = to([v.x_m, v.y_m]);
    return '<circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="3.2" class="veh"><title>' + esc(v.vehicle_class) + " · " + fmt(v.speed_mps * 3.6) + " km/h</title></circle>";
  }).join("");
  return '<svg class="map live" viewBox="0 0 640 400" role="img" aria-label="' + label + '"><rect width="640" height="400" fill="url(#mapgrid)"/>' +
    '<defs><pattern id="mapgrid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#9AA5B8" stroke-opacity=".12"/></pattern></defs>' + roads + cars + "</svg>";
}
function liveLegend() {
  const geo = LIVE.geo[LIVE.network];
  return legend() + '<p class="sub">' + (geo ? geo.features.length + " đoạn đường từ " + esc(geo.source) + (geo.attribution ? " · " + esc(geo.attribution) : "") : "") +
    " · " + LIVE.s.cls.size + " đoạn có phân loại · " + LIVE.s.veh.size + " phương tiện đã thấy</p>";
}

function kpiTiles() {
  const k = LIVE.s.kpi || LIVE.info?.details?.kpi;
  if (!k) return empty("Chưa có kpi_summary", LIVE.mode === "LIVE SIMULATION" ? "Đang chạy, KPI phát khi kết thúc" : "KPI_ABSENT");
  const rows = [["Chuyến đã lập lịch", k.scheduled, "", "clock"], ["Chuyến hoàn tất", k.completed, "", "junction"],
    ["Trễ người", k.person_delay_person_s, "người·s", "crowd"],
    [k.vehicle_delay_basis === "SUMO_TIME_LOSS_COMPLETED" ? "Trễ xe (time loss SUMO)" : "Trễ xe", k.vehicle_delay_s, "s", "car"]];
  return '<div class="kpis">' + rows.map(([l, v, u, i]) => '<div class="kpi raised"><span class="kpi-icon pressed">' + icon(i) + "</span><div><p>" + l + '</p><p class="kpi-value mono">' + fmt(v, 0) + " <small>" + u + "</small></p></div><span></span></div>").join("") + "</div>";
}

/* Alert queue built only from real events: safety gate, DPLA warnings, congested edges, citizen reports. */
function alertQueue() {
  const s = LIVE.s, items = [];
  s.safety.slice(0, 8).forEach(a => items.push({p: a.failed_closed ? "p0" : "p2", icon: a.failed_closed ? "lock" : "incident-report", title: a.code,
    meta: "t = " + fmt(a.t, 0) + " s · safety_event" + (a.failed_closed ? " · đã khóa an toàn" : "")}));
  [...s.lanes.values()].filter(l => l.warning_remaining_s != null).forEach(l => items.push({p: "p1", icon: "priority-lane",
    title: "Làn " + l.lane_id + " · " + l.state, meta: "còn " + fmt(l.warning_remaining_s, 0) + " s cảnh báo · lane_snapshot"}));
  const jam = [...s.cls.values()].filter(c => c.label === "CONGESTED");
  if (jam.length) items.push({p: "p2", icon: "traffic-congested", title: jam.length + " đoạn ùn tắc",
    meta: jam.slice(0, 3).map(c => c.edge_id).join(", ") + " · traffic_classification"});
  (LIVE.incidents || []).filter(x => x.status === "RECEIVED").slice(0, 4).forEach(x => items.push({p: "p3", icon: "incident-report",
    title: "Phản ánh: " + (CATEGORY[x.category] || x.category), meta: (x.edge_id || "không rõ vị trí") + " · người dân (mock)"}));
  const order = {p0: 0, p1: 1, p2: 2, p3: 3};
  items.sort((a, b) => order[a.p] - order[b.p]);
  return items.length
    ? '<ol class="alerts">' + items.slice(0, 7).map(a => '<li class="alert raised" data-p="' + a.p + '"><span class="kpi-icon pressed">' + icon(a.icon) + "</span><div><b>" + esc(a.title) + "</b><small>" + esc(a.meta) + "</small></div>" + badge(a.p) + "</li>").join("") + "</ol>"
    : empty("Không có cảnh báo", "Chưa có safety_event, cảnh báo làn, đoạn CONGESTED hay phản ánh mới");
}

/* Queues per edge from SUMO vehicle snapshots: vehicles at or below 0.1 m/s in the last 60 s of sim time. */
function edgeQueues() {
  const s = LIVE.s, since = (s.simTime ?? 0) - 60, by = new Map();
  for (const v of s.veh.values()) {
    if (v.t == null || v.t < since || !v.edge_id || v.edge_id.startsWith(":")) continue;
    const e = by.get(v.edge_id) || {edge: v.edge_id, n: 0, halted: 0, speed: 0};
    e.n++; e.speed += v.speed_mps || 0; if ((v.speed_mps ?? 1) <= 0.1) e.halted++;
    by.set(v.edge_id, e);
  }
  const rows = [...by.values()].sort((a, b) => b.halted - a.halted || b.n - a.n).slice(0, 10);
  return rows.length
    ? '<div class="table-well well"><table><thead><tr><th>Đoạn</th><th>Xe đứng yên</th><th>Xe trên đoạn</th><th>Tốc độ TB (km/h)</th></tr></thead><tbody>' +
      rows.map(r => "<tr><td class='mono'>" + esc(r.edge) + "</td><td class='mono'><b>" + r.halted + "</b></td><td class='mono'>" + r.n + "</td><td class='mono'>" + fmt(r.speed / r.n * 3.6, 1) + "</td></tr>").join("") +
      "</tbody></table></div><p class='sub'>Từ vehicle_snapshot (mẫu xe SUMO) trong 60 s mô phỏng gần nhất, t = " + fmt(s.simTime, 0) + " s. Hàng chờ không đếm từ camera: ảnh camera công khai chỉ để xem.</p>"
    : empty("Chưa có vehicle_snapshot gần đây", "Kịch bản này không phát vị trí xe, hoặc chưa tới bước có xe");
}

function laneCountdown() {
  const lanes = [...LIVE.s.lanes.values()];
  const warn = lanes.find(l => l.warning_remaining_s != null) || lanes[0];
  if (!warn) return empty("Chưa có lane_snapshot", LIVE.network === "dpla-lab-v1" ? "Chọn bản ghi S3-FIXTURE" : "DPLA chỉ có trên dpla-lab-v1");
  const recorded = LIVE.mode === "RECORDED REPLAY";
  const merged = new Map();
  for (const x of LIVE.s.laneLog) {  // dpla_state and lane_snapshot often report the same change: one row, both sources
    const key = x.t + "|" + x.lane + "|" + x.to, m = merged.get(key);
    if (m) { if (!m.kind.includes(x.kind)) m.kind += " + " + x.kind; if (m.warn == null) m.warn = x.warn; if (!m.from) m.from = x.from; }
    else merged.set(key, {...x});
  }
  const log = [...merged.values()].sort((a, b) => (a.t ?? 0) - (b.t ?? 0));
  const tl = log.length
    ? '<div class="table-well well"><table><thead><tr><th>t (s)</th><th>Làn</th><th>Chuyển trạng thái</th><th>Nguồn</th></tr></thead><tbody>' +
      log.slice(-30).map(x => "<tr><td class='mono'>" + fmt(x.t, 0) + "</td><td class='mono'>" + esc(x.lane) + "</td><td>" + (x.from ? esc(x.from) + " → " : "") + "<b>" + esc(x.to) + "</b>" +
        (x.warn != null ? " · cảnh báo " + fmt(x.warn, 0) + " s" : "") + "</td><td class='mono'>" + esc(x.kind) + "</td></tr>").join("") + "</tbody></table></div>" +
      "<p class='sub'>" + log.length + " lần chuyển trạng thái" + (log.length > 30 ? ", hiện 30 lần cuối" : "") + ".</p>"
    : "";
  return '<div class="count-ring raised"><span class="mono huge">' + (warn.warning_remaining_s != null ? fmt(warn.warning_remaining_s, 0) : "—") + "</span><small>" +
    (warn.warning_remaining_s != null ? "giây cảnh báo còn lại" : "không có cảnh báo đang chạy") + "</small></div><p class='sub'>" + (recorded ? "Trạng thái cuối bản ghi · " : "") + "Làn <b class='mono'>" + esc(warn.lane_id) + "</b> · " + esc(warn.state) + " · t = " + fmt(warn.t, 0) + " s</p>" +
    (tl ? "<h4 class='sub'>Diễn biến kích hoạt</h4>" + tl : "");
}

const LV = {
  d1: () => '<div class="grid d1">' +
    panel("Bản đồ mạng " + esc(LIVE.network), '<div class="map-well well">' + liveMap() + "</div>" + liveLegend(), {src: modeTag(), sub:"t = " + fmt(LIVE.s.simTime, 0) + " s mô phỏng · " + esc(LIVE.runId)}) +
    '<div class="stack">' + panel("Chỉ số chính", kpiTiles(), {src: modeTag()}) +
    panel("Hàng cảnh báo", alertQueue(), {src: modeTag(), sub: "Gộp từ sự kiện SUMO và phản ánh người dân"}) + "</div></div>",

  d2: () => {
    const sig = [...LIVE.s.signals.values()];
    return '<div class="grid d4">' +
      panel("Trạng thái đèn", sig.length ? '<div class="table-well well"><table><thead><tr><th>Đèn</th><th>Trạng thái pha</th><th>t (s)</th></tr></thead><tbody>' + sig.slice(0, 12).map(x => "<tr><td class='mono'>" + esc(x.signal_id) + "</td><td class='mono sig'>" + esc(x.actual_state).replace(/G/g, "<b class=g>G</b>").replace(/r/g, "<b class=r>r</b>").replace(/y/g, "<b class=y>y</b>") + "</td><td class='mono'>" + fmt(x.t, 0) + "</td></tr>").join("") + "</tbody></table></div><p class='sub'>Chuỗi pha SUMO: G/g xanh, y vàng, r đỏ, mỗi ký tự là một luồng rẽ.</p>" : empty("Chưa có signal_state", "Kịch bản không phát trạng thái đèn"), {src: modeTag()}) +
      panel("Quyết định bộ điều khiển", LIVE.s.decisions.length ? '<div class="table-well well"><table><thead><tr><th>t (s)</th><th>Bộ điều khiển</th><th>Hành động</th><th>Lý do</th></tr></thead><tbody>' + LIVE.s.decisions.slice(0, 12).map(d => "<tr><td class='mono'>" + fmt(d.t, 0) + "</td><td>" + esc(d.controller) + "</td><td>" + esc(d.action) + "</td><td>" + esc(d.reason) + "</td></tr>").join("") + "</tbody></table></div>" : empty("Bản ghi này không có controller_decision", "S1-FIXTURE ghi quyết định bộ điều khiển; S1-SINGLE trên Văn Thánh V2 chỉ ghi signal_state"), {src: modeTag()}) +
      panel("Hàng chờ theo đoạn", edgeQueues(), {src: modeTag() + srcTag("UNAVAILABLE", "Đếm xe từ camera UNAVAILABLE"), cls:"span-2"}) + "</div>";
  },

  d3: () => {
    const lanes = [...LIVE.s.dpla.values()], snaps = [...LIVE.s.lanes.values()];
    const body = lanes.length || snaps.length
      ? '<div class="table-well well"><table><thead><tr><th>Làn</th><th>Trạng thái</th><th>Xác minh</th><th>Nguồn ước lượng / xe</th><th>t (s)</th></tr></thead><tbody>' +
        lanes.map(l => "<tr><td class='mono'>" + esc(l.lane_id) + "</td><td><b>" + esc(l.state) + "</b></td><td>" + (l.verified ? "Có" : "Không") + "</td><td>" + esc(l.estimator_source) + "</td><td class='mono'>" + fmt(l.t, 0) + "</td></tr>").join("") +
        snaps.map(l => "<tr><td class='mono'>" + esc(l.lane_id) + "</td><td><b>" + esc(l.state) + "</b>" + (l.warning_remaining_s != null ? " · cảnh báo " + l.warning_remaining_s + " s" : "") + "</td><td>" + (l.observed ? "Quan sát" : "Chưa") + "</td><td>" + fmt(l.occupants, 0) + " xe</td><td class='mono'>" + fmt(l.t, 0) + "</td></tr>").join("") + "</tbody></table></div>"
      : empty("Chưa có dpla_state / lane_snapshot", LIVE.network === "dpla-lab-v1" ? "DPLA_FIXTURE_STATE_UNAVAILABLE" : "DPLA chỉ có trên mạng dpla-lab-v1; Văn Thánh BLOCKED");
    return '<div class="grid d4">' + panel("Trạng thái làn ưu tiên", body, {src: modeTag() + srcTag("BLOCKED", "Văn Thánh BLOCKED"), sub:"Mạng " + esc(LIVE.network)}) +
      panel("Đếm ngược", laneCountdown(), {src: modeTag()}) + "</div>";
  },

  d4: () => '<div class="grid d4">' +
    panel("So sánh hai bản ghi cùng mạng, seed, tải", '<div class="whatif"><label>Bản ghi A <select id="wa">' + runOptions(LIVE.runId) + '</select></label><label>Bản ghi B <select id="wb">' + runOptions("") + '</select></label><button class="primary" id="wgo" type="button">So sánh</button></div><div id="wout" class="whatif-out">' + empty("Chọn bản ghi B", "/v1/twin/what-if cần hai bản ghi cùng network_sha256, seed và tải") + "</div>", {src: srcTag("RECORDED REPLAY"), cls:"span-2"}) +
    panel("Digital Twin 3D", '<p class="sub">Mạng ' + esc(LIVE.network) + ' dựng 3D trong trình duyệt, xe chạy theo vehicle_snapshot, đèn theo signal_state của bản ghi này.</p><a class="action" href="../twin/?run=' + encodeURIComponent(LIVE.runId) + '">Mở Digital Twin 3D</a>', {src: modeTag()}) +
    panel("Mạng hiện tại", '<div class="map-well well">' + liveMap() + "</div>", {src: modeTag()}) + "</div>",

  d5: () => '<div class="grid d5">' +
    panel("KPI bản ghi", kpiTiles(), {src: modeTag(), cls:"span-2", sub:esc(LIVE.runId)}) +
    panel("Mô hình đã đăng ký", '<div id="models">' + empty("Đang tải /v1/models", "") + "</div>", {src: srcTag("RECORDED REPLAY", "Registry")}) +
    panel("Sự kiện theo loại", '<div class="table-well well"><table><tbody>' + Object.entries(LIVE.s.counts).sort((a, b) => b[1] - a[1]).map(([k, n]) => "<tr><td class='mono'>" + k + "</td><td class='mono'>" + n + "</td></tr>").join("") + "</tbody></table></div>", {src: modeTag()}) +
    panel("Xuất bằng chứng", (LIVE.mode === "RECORDED REPLAY" ? '<a class="action" href="/v1/runs/' + encodeURIComponent(LIVE.runId) + '/export">Tải ZIP bằng chứng (SHA-256)</a>' : empty("Chờ run kết thúc", "Export chỉ có cho bản ghi đã kết thúc")) + "<p class='sub'>Xu hướng theo lượt chạy nằm ở bảng Lịch sử; chuỗi theo tuần trên đường thật và fairness non-inferiority vẫn UNAVAILABLE.</p>", {src: modeTag(), cls:"span-2"}) + "</div>"
};

let runList = [];
function runOptions(selected) {
  return '<option value="">—</option>' + runList.map(r => '<option value="' + esc(r.id) + '"' + (r.id === selected ? " selected" : "") + ">" + esc(r.label) + "</option>").join("");
}

async function afterRender(id) {
  if (id === "d5") {
    try {
      const m = await API.models();
      const box = document.getElementById("models");
      if (box) box.innerHTML = '<ul class="model-list">' + m.map(x => "<li><b class='mono'>" + esc(x.model_id) + "</b> <span class='src-tag' data-src='" + (x.status === "AVAILABLE" ? "RECORDED REPLAY" : x.status === "BLOCKED" ? "BLOCKED" : "DEMO") + "'>" + esc(x.status) + "</span>" + (x.horizons_s ? " <small>H" + x.horizons_s.map(h => h / 60).join("/H") + "</small>" : "") + "</li>").join("") + "</ul>";
    } catch (err) { const box = document.getElementById("models"); if (box) box.innerHTML = empty("Registry không khả dụng", err.code); }
  }
  if (id === "d4") {
    document.getElementById("wgo")?.addEventListener("click", async () => {
      const a = document.getElementById("wa").value, b = document.getElementById("wb").value, out = document.getElementById("wout");
      try {
        const r = await API.twin("what-if", a, b);
        if (r.status !== "AVAILABLE") { out.innerHTML = empty("Không so sánh được", r.reason); return; }
        const keys = [...new Set([...Object.keys(r.base.kpi || {}), ...Object.keys(r.variant.kpi || {})])].filter(k => typeof (r.base.kpi || {})[k] === "number" && typeof (r.variant.kpi || {})[k] === "number");
        const norm = (r.comparable || []).filter(c => c.status !== "UNAVAILABLE");
        out.innerHTML = (norm.length ? '<p class="sub">Chỉ số chuẩn hóa (khóa khác nhau giữa hai họ KPI được ghép theo định nghĩa)</p><div class="deltas">' + norm.map(c =>
          '<div class="delta-card raised"><small class="mono">' + esc(c.metric) + '</small><p class="mono"><span class="muted">' + fmt(c.base) + "</span> → " + fmt(c.variant) + "</p>" +
          (c.change_pct == null || c.status !== "COMPARABLE" ? "" : '<span class="delta flat mono">' + (c.change_pct < 0 ? "▼ " : "▲ ") + fmt(c.change_pct) + "%</span>") +
          (c.status === "COMPARABLE" ? "" : '<small class="muted">Không tính % thay đổi: định nghĩa khác (' + esc(c.base_key) + " ↔ " + esc(c.variant_key) + ")</small>") + "</div>").join("") + '</div><p class="sub">Mọi chỉ số cùng tên</p>' : "") +
          '<div class="deltas">' + keys.map(k => {
          const x = r.base.kpi[k], y = r.variant.kpi[k], d = x ? (y - x) / Math.abs(x) * 100 : null;
          return '<div class="delta-card raised"><small class="mono">' + esc(k) + '</small><p class="mono"><span class="muted">' + fmt(x) + "</span> → " + fmt(y) + "</p>" + (d == null ? "" : '<span class="delta flat mono">' + (d < 0 ? "▼ " : "▲ ") + fmt(d) + "%</span>") + "</div>";
        }).join("") + "</div>";
      } catch (err) { out.innerHTML = empty("Không so sánh được", err.code); }
    });
  }
}

let redraw = null;
function scheduleRedraw() {
  if (redraw) return;
  redraw = setTimeout(() => { redraw = null; const id = location.hash.slice(1) || "d1"; if (!["d4"].includes(id)) show(id); }, 800);
}

async function selectRun(id) {
  LIVE.stop?.(); LIVE.stop = null;
  if (!id) { LIVE.active = false; labelDataState(); show(location.hash.slice(1) || "d1"); return; }
  LIVE.runId = id; LIVE.s = freshState(); LIVE.active = true; LIVE.geoError = null;
  setConn("Đang đọc " + id + "…", "DEMO");
  try {
    const info = await API.dashboard(1, id);
    LIVE.info = info;
    LIVE.mode = info.mode === "LIVE SIMULATION" ? "LIVE SIMULATION" : "RECORDED REPLAY";
    LIVE.network = info.scope || (info.map || "").split("/")[3];
    if (LIVE.network && !LIVE.geo[LIVE.network]) {
      try { LIVE.geo[LIVE.network] = await API.map(LIVE.network); } catch (err) { LIVE.geoError = err.code; }
    }
    if (LIVE.mode === "LIVE SIMULATION") {
      LIVE.stop = API.stream(id, {onEvent: e => { reduce(e); scheduleRedraw(); }, onState: st => {
        setConn((st.channel || "") + " · " + (st.state || st.error || ""), st.error ? "UNAVAILABLE" : "LIVE SIMULATION");
        if (st.state) setRunLabel(id, st.state);
        if (st.terminal) { LIVE.mode = "RECORDED REPLAY"; labelDataState(); refreshRuns(id); }
      }});
    } else {
      for (const kind of ["kpi_summary", "traffic_classification", "signal_state", "controller_decision", "safety_event", "dpla_state", "lane_snapshot", "simulation_status"]) {
        try { (await API.replayAll(id, kind, 12)).forEach(reduce); } catch { /* kind not in legacy archive */ }
      }
      try { (await API.replayAll(id, "vehicle_snapshot", 12)).forEach(reduce); } catch { /* optional */ }
      setConn("RECORDED REPLAY · " + id + " · checksum đã kiểm", "RECORDED REPLAY");
    }
  } catch (err) {
    LIVE.mode = "UNAVAILABLE";
    setConn(id + " · " + (err.code || err.message), "UNAVAILABLE");
  }
  labelDataState();
  show(location.hash.slice(1) || "d1");
}

function labelDataState() {
  const opt = document.querySelector('#data-state option[value="ready"]');
  if (opt) opt.textContent = "Có dữ liệu (" + (LIVE.active ? LIVE.mode : "DEMO") + ")";
}

function setRunLabel(id, state) {
  const run = runList.find(r => r.id === id);
  if (!run) return;
  run.label = run.label.replace(/ · [A-Z_]+ · /, " · " + state + " · ");
  const opt = [...document.getElementById("run-pick").options].find(o => o.value === id);
  if (opt) opt.textContent = run.label;
}

// operator sign-in: needed on the campus network to start runs and decide on reports
async function operatorBar() {
  const box = document.getElementById("op-state"), form = document.getElementById("op-form");
  let me;
  try { me = await API.me(); } catch { return; }
  LIVE.me = me;
  if (me.role === "operator") {
    box.innerHTML = "Điều hành: <b>" + esc(me.username) + '</b> <button type="button" id="op-out">Đăng xuất</button>';
    document.getElementById("op-out").onclick = async () => { await API.logout().catch(() => {}); operatorBar(); };
    form.hidden = true;
    return;
  }
  box.innerHTML = me.lan ? '<button type="button" id="op-in">Đăng nhập điều hành</button>' : "";
  document.getElementById("op-in")?.addEventListener("click", () => { form.hidden = !form.hidden; });
  form.onsubmit = async e => {
    e.preventDefault();
    const msg = document.getElementById("op-msg");
    try {
      const r = await API.signIn(document.getElementById("op-user").value, document.getElementById("op-pass").value);
      document.getElementById("op-pass").value = "";
      msg.textContent = r.role === "operator" ? "" : "Tài khoản này là người dân, không có quyền điều hành.";
      operatorBar();
    } catch (err) { msg.textContent = err.code === "LOGIN_FAILED" ? "Sai tên hoặc mật khẩu." : err.code; }
  };
}
const NEED_OPERATOR = "Cần đăng nhập người điều hành (nút Đăng nhập điều hành)";

function setConn(text, src) {
  const el = document.getElementById("conn");
  el.textContent = text; el.dataset.src = src;
}

async function refreshRuns(select) {
  const [caps, runs] = await Promise.all([API.capabilities(), API.runs(30)]);
  runList = [...runs.map(r => ({id:r.run_id, label:r.scenario_id + " · " + r.state + " · " + r.run_id.slice(0, 10)})),
    ...caps.historical_replay_ids.map(x => ({id:x, label:"Lưu trữ · " + x}))];
  const pick = document.getElementById("run-pick");
  // online, the dashboard never falls back to the DEMO data set: it opens the newest real run
  const latest = runs.find(r => r.state === "COMPLETED") || runs[0];
  const chosen = select || LIVE.runId || latest?.run_id || caps.historical_replay_ids[0] || "";
  pick.innerHTML = (runList.length ? "" : '<option value="">Chưa có bản ghi nào</option>') + runOptions(chosen).replace('<option value="">—</option>', "");
  if (chosen) pick.value = chosen;
  return chosen;
}

async function initLive() {
  if (!(await API.online())) return;
  LIVE.online = true;
  document.body.classList.add("online");
  show(location.hash.slice(1) || "d1");  // replace the DEMO view at once
  const pollIncidents = async () => {
    try { LIVE.incidents = (await API.incidents()).incidents; } catch { /* keep last list */ }
    setTimeout(pollIncidents, 15000);
  };
  pollIncidents();
  document.getElementById("live-bar").hidden = false;
  operatorBar();
  if ((location.hash.slice(1) || "d1") === "d3") incidentsPanel();
  if ((location.hash.slice(1) || "d1") === "d5") historyPanel();
  if ((location.hash.slice(1) || "d1") === "d2") cameraPanel();
  try {
    const r = await API.ready();
    setConn("Backend " + r.status + " · SUMO " + (r.checks.sumo ? "có" : "thiếu") + " · mạng V2 " + (r.checks.v2_network ? "có" : "thiếu"), r.status === "READY" ? "LIVE SIMULATION" : "UNAVAILABLE");
    const cat = (await API.catalog()).scenarios;
    const sc = document.getElementById("nr-scenario"), ld = document.getElementById("nr-load");
    sc.innerHTML = cat.map(x => '<option value="' + x.scenario_id + '"' + (x.available ? "" : " disabled") + ">" + x.scenario_id + " · " + x.network_id + (x.available ? "" : " · " + x.reason) + "</option>").join("");
    const loads = () => { const x = cat.find(c => c.scenario_id === sc.value); ld.innerHTML = (x?.loads || []).map(l => "<option>" + l + "</option>").join(""); };
    sc.addEventListener("change", loads); loads();
    const first = await refreshRuns();
    if (first && !LIVE.active) selectRun(first);
  } catch (err) { setConn("Backend lỗi · " + (err.code || err.message), "UNAVAILABLE"); }
  document.getElementById("run-pick").addEventListener("change", e => selectRun(e.target.value));
  document.getElementById("run-new").addEventListener("click", () => { const f = document.getElementById("run-form"); f.hidden = !f.hidden; });
  document.getElementById("run-form").addEventListener("submit", async e => {
    e.preventDefault();
    const sc = document.getElementById("nr-scenario").value;
    const cat = (await API.catalog()).scenarios.find(c => c.scenario_id === sc);
    try {
      const r = await API.startRun({scenario_id:sc, network_id:cat.network_id, seed:Number(document.getElementById("nr-seed").value), load:document.getElementById("nr-load").value, forecast:"off", streaming:true});
      document.getElementById("run-form").hidden = true;
      await refreshRuns(r.run_id);
      selectRun(r.run_id);
    } catch (err) { setConn(err.code === "OPERATOR_ACCOUNT_REQUIRED" ? NEED_OPERATOR : "Không chạy được · " + (err.code || err.message), "UNAVAILABLE"); }
  });
}

let incidentTimer = null, incidentHtml = null, incidentAt = 0, incidentNote = "";
async function incidentsPanel(force) {
  clearTimeout(incidentTimer);
  if ((location.hash.slice(1) || "d1") !== "d3") return;
  const view = document.getElementById("view");
  let box = document.getElementById("incidents");
  if (!box) {
    const grid = view.querySelector(".grid") || view;
    grid.insertAdjacentHTML("beforeend", panel("Phản ánh từ người dân", '<div id="incidents">' + empty("Đang tải /v1/mock/incidents", "") + "</div>",
      {src: srcTag("OBSERVED", "Người dân gửi"), cls:"span-2", sub:"Gửi từ Citizen App bằng tài khoản người dân. Lưu trên hệ thống, chưa chuyển cho cơ quan nào."}));
    box = document.getElementById("incidents");
    box.addEventListener("click", async e => {
      const b = e.target.closest("button[data-id]");
      if (!b) return;
      b.disabled = true;
      try { await API.setIncident(b.dataset.id, b.dataset.status); incidentNote = ""; }
      catch (err) { incidentNote = err.code === "OPERATOR_ACCOUNT_REQUIRED" ? "Cần đăng nhập người điều hành: bấm \"Đăng nhập điều hành\" ở thanh trên." : "Không cập nhật được: " + err.code; }
      incidentsPanel(true);
    });
  }
  if (!force && incidentHtml && Date.now() - incidentAt < 8000) {
    box.innerHTML = incidentHtml;
    incidentTimer = setTimeout(() => incidentsPanel(true), 8000 - (Date.now() - incidentAt));
    return;
  }
  incidentAt = Date.now();
  try {
    const r = await API.incidents();
    LIVE.incidents = r.incidents;
    box.innerHTML = r.incidents.length
      ? '<div class="table-well well"><table><thead><tr><th>Lúc</th><th>Loại</th><th>Vị trí</th><th>Ghi chú</th><th>Người gửi</th><th>Trạng thái</th><th></th></tr></thead><tbody>' +
        r.incidents.map(x => "<tr><td class='mono'>" + new Date(x.created_utc_s * 1000).toLocaleTimeString("vi-VN") + "</td><td><b>" + esc(CATEGORY[x.category] || x.category) + "</b></td><td class='mono'>" + esc(x.edge_id || "—") +
          "</td><td>" + esc(x.note || "—") + "</td><td class='mono'>" + esc(x.alias) + "</td><td>" + esc({RECEIVED:"Mới", ACKNOWLEDGED:"Đã tiếp nhận", DISMISSED:"Đã bỏ qua"}[x.status] || x.status) + "</td><td>" +
          (x.status === "RECEIVED" ? '<button type="button" data-id="' + esc(x.incident_id) + '" data-status="ACKNOWLEDGED">Tiếp nhận</button> <button type="button" data-id="' + esc(x.incident_id) + '" data-status="DISMISSED">Bỏ qua</button>' : "") + "</td></tr>").join("") + "</tbody></table></div>"
      : empty("Chưa có phản ánh", "Người dân gửi từ Citizen App, mục Phản ánh");
    if (incidentNote) box.insertAdjacentHTML("afterbegin", '<p class="sub" role="alert"><b>' + esc(incidentNote) + "</b></p>");
  } catch (err) { box.innerHTML = empty("Không đọc được phản ánh", err.code); }
  incidentHtml = box.innerHTML;
  incidentTimer = setTimeout(() => incidentsPanel(true), 10000);
}

function spark(values) {
  const v = values.filter(x => x != null);
  if (v.length < 2) return "";
  const lo = Math.min(...v), hi = Math.max(...v), w = 120, h = 28;
  const pts = values.map((x, i) => x == null ? null : [i / (values.length - 1) * w, h - 2 - (hi > lo ? (x - lo) / (hi - lo) : .5) * (h - 4)]).filter(Boolean);
  return '<svg class="spark" viewBox="0 0 ' + w + " " + h + '" aria-hidden="true"><polyline fill="none" stroke="var(--focus)" stroke-width="2" points="' + pts.map(p => p.join(",")).join(" ") + '"/></svg>';
}
const mean = a => { const v = a.filter(x => x != null); return v.length ? v.reduce((s, x) => s + x, 0) / v.length : null; };

function cameraPanel() {
  if ((location.hash.slice(1) || "d1") !== "d2" || document.getElementById("cams") || !window.HCMCCameras) return;
  const grid = document.getElementById("view").querySelector(".grid") || document.getElementById("view");
  grid.insertAdjacentHTML("beforeend", panel("Camera công khai quanh Văn Thánh", '<div id="cams">' + empty("Đang đọc /v1/cameras", "") + "</div>",
    {src: srcTag("OBSERVED", "OBSERVED · camera công khai"), cls: "span-2", sub: "Chỉ hiển thị ảnh của Sở Xây dựng TP.HCM; không lưu, không đưa vào mô phỏng"}));
  window.HCMCCameras.mount(document.getElementById("cams"));
}

async function historyPanel() {
  if ((location.hash.slice(1) || "d1") !== "d5" || document.getElementById("history")) return;
  const grid = document.getElementById("view").querySelector(".grid") || document.getElementById("view");
  grid.insertAdjacentHTML("beforeend", panel("Lịch sử các lượt chạy", '<div id="history">' + empty("Đang đọc /v1/research/run-history", "") + "</div>",
    {src: srcTag("RECORDED REPLAY", "Lịch sử SUMO"), cls: "span-2", sub: "Mỗi dòng là trung bình các lượt đã hoàn tất, đọc từ bản ghi đã kiểm checksum. Không phải số liệu đường thật theo tuần."}));
  const box = document.getElementById("history");
  try {
    const r = await API.get("/v1/research/run-history?limit=100");
    const groups = new Map();
    for (const x of [...r.runs].reverse()) {
      const key = x.scenario_id + " · " + x.network_id + " · " + x.load;
      const g = groups.get(key) || []; g.push(x); groups.set(key, g);
    }
    box.innerHTML = groups.size
      ? '<div class="table-well well"><table><thead><tr><th>Kịch bản · mạng · tải</th><th>Lượt</th><th>Hoàn tất TB</th><th>Trễ xe TB (s)</th><th>Trễ người TB (người·s)</th><th>Xu hướng trễ xe</th><th>Lần cuối</th></tr></thead><tbody>' +
        [...groups].map(([k, g]) => {
          const vd = g.map(x => x.kpi?.vehicle_delay_s ?? null), basis = g.find(x => x.kpi?.vehicle_delay_basis)?.kpi.vehicle_delay_basis;
          return "<tr><td>" + esc(k) + "</td><td class='mono'>" + g.length + (vd.filter(v => v != null).length !== g.length ? " <small>(" + vd.filter(v => v != null).length + " có trễ xe)</small>" : "") + "</td><td class='mono'>" + fmt(mean(g.map(x => x.kpi?.completed ?? null)), 0) + "</td><td class='mono'>" + fmt(mean(vd), 0) +
            (basis === "SUMO_TIME_LOSS_COMPLETED" ? " <small>time loss</small>" : "") + "</td><td class='mono'>" + fmt(mean(g.map(x => x.kpi?.person_delay_person_s ?? null)), 0) + "</td><td>" + spark(vd) + "</td><td class='mono'>" + new Date(g[g.length - 1].created_utc_s * 1000).toLocaleString("vi-VN") + "</td></tr>";
        }).join("") + "</tbody></table></div>"
      : empty("Chưa có lượt hoàn tất", "Chạy kịch bản bằng nút \"Chạy SUMO mới\"");
  } catch (err) { box.innerHTML = empty("Không đọc được lịch sử", err.code); }
}

window.liveView = id => LIVE.active && LV[id] ? LV[id]()
  : LIVE.online ? '<div class="grid">' + panel("Đang nối dữ liệu thật", empty("Đang mở bản ghi mới nhất", "Chưa có bản ghi thì bấm \"Chạy SUMO mới\""), {src: srcTag("LIVE SIMULATION", "Backend")}) + "</div>"
  : null;
window.liveAfter = id => { if (LIVE.active) afterRender(id); if (LIVE.online && id === "d3") incidentsPanel(); if (LIVE.online && id === "d5") historyPanel(); if (LIVE.online && id === "d2") cameraPanel(); };
initLive();
