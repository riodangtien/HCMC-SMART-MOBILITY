"use strict";
const data = window.dashData;
const root = document.documentElement;
const $ = id => document.getElementById(id);
const ICONS = "../design-system/icons/outline/";
const icon = (name, label = "") => '<img class="icon" src="' + ICONS + name + '.svg" alt="' + label + '" width="24" height="24">';
const SHAPES = {
  p0: '<path d="M5 2h10l4 8-4 8H5l-4-8Z"/>', p1: '<path d="M10 1l9 9-9 9-9-9Z"/>',
  p2: '<circle cx="10" cy="10" r="8"/>', p3: '<rect x="2" y="2" width="16" height="16" rx="2"/>'
};
const PRIORITY = {p0:"Khẩn cấp", p1:"Cao", p2:"Vừa", p3:"Thấp", p4:"Thông thường"};
const badge = p => '<span class="pbadge mono">' + (SHAPES[p] ? '<svg viewBox="0 0 20 20" aria-hidden="true" fill="var(--priority-' + p + '-hex)">' + SHAPES[p] + "</svg>" : "") +
  p.toUpperCase() + '<span class="sr"> · ' + PRIORITY[p] + "</span></span>";
const srcTag = (src, text) => '<span class="src-tag" data-src="' + src + '">' + (text || src) + "</span>";

function traffic(vc) {
  if (vc < .7) return {key:"free", dash:"", label:"Thông thoáng"};
  if (vc < .95) return {key:"slow", dash:"15 10", label:"Chậm"};
  if (vc < 1.2) return {key:"congested", dash:"5 5", label:"Ùn tắc"};
  return {key:"stopped", dash:"1 9", label:"Tê liệt"};
}

function mapSvg({override = {}, heat = true, focus = null, label = "Bản đồ mạng mô phỏng"} = {}) {
  const {nodes, edges, hotspots} = data.network;
  const roads = edges.map(([a, b, vc]) => {
    const v = override[a + "-" + b] ?? vc;
    const t = traffic(v);
    const [x1, y1] = nodes[a], [x2, y2] = nodes[b];
    return '<line x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '" class="road-base"/>' +
      '<line x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '" stroke="var(--color-traffic-' + t.key + '-hex)" stroke-dasharray="' + t.dash + '" class="road"><title>' + a.toUpperCase() + "–" + b.toUpperCase() + " · " + t.label + " · V/C " + v.toFixed(2).replace(".", ",") + "</title></line>";
  }).join("");
  const glow = heat ? hotspots.map(([x, y, r, vc], i) =>
    '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="url(#heat' + (vc >= 1.2 ? "Hot" : "Warm") + ')" opacity=".85"/>').join("") : "";
  const dots = Object.entries(nodes).map(([k, [x, y]]) =>
    '<g class="node' + (k === focus ? " focus" : "") + '"><circle cx="' + x + '" cy="' + y + '" r="' + (k === focus ? 9 : 5) + '"/><text x="' + (x + 9) + '" y="' + (y - 9) + '">' + k.toUpperCase() + "</text></g>").join("");
  return '<svg class="map" viewBox="0 0 640 400" role="img" aria-label="' + label + '">' +
    '<defs><radialGradient id="heatHot"><stop offset="0" stop-color="var(--color-traffic-stopped-hex)" stop-opacity=".55"/><stop offset="1" stop-color="var(--color-traffic-stopped-hex)" stop-opacity="0"/></radialGradient>' +
    '<radialGradient id="heatWarm"><stop offset="0" stop-color="var(--color-traffic-congested-hex)" stop-opacity=".45"/><stop offset="1" stop-color="var(--color-traffic-congested-hex)" stop-opacity="0"/></radialGradient>' +
    '<pattern id="mapgrid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#9AA5B8" stroke-opacity=".12"/></pattern></defs>' +
    '<rect width="640" height="400" fill="url(#mapgrid)"/><path d="M0 268C120 250 200 290 300 272S520 240 640 262" class="river"/>' +
    glow + roads + dots + "</svg>";
}

function legend() {
  return '<ul class="legend">' + [["free", "", "Thông thoáng"], ["slow", "15 10", "Chậm"], ["congested", "5 5", "Ùn tắc"], ["stopped", "1 9", "Tê liệt"]].map(([k, d, l]) =>
    '<li><svg viewBox="0 0 34 10" aria-hidden="true"><path d="M3 5h28" stroke="var(--color-traffic-' + k + '-hex)" stroke-width="4" stroke-linecap="round" stroke-dasharray="' + d + '"/></svg>' + l + "</li>").join("") +
    '<li><span class="mono">—</span> Chưa rõ V/C</li></ul>';
}

function lineChart(values, {w = 520, h = 160, max = null, target = null, color = "var(--color-brand-primary)", labels = null, area = true} = {}) {
  const top = max ?? Math.max(...values) * 1.15, pad = 24;
  const x = i => pad + i * (w - pad * 2) / (values.length - 1);
  const y = v => h - pad - v / top * (h - pad * 2);
  const path = values.map((v, i) => (i ? "L" : "M") + x(i).toFixed(1) + " " + y(v).toFixed(1)).join("");
  const grid = [0.25, 0.5, 0.75, 1].map(f => '<line x1="' + pad + '" x2="' + (w - pad) + '" y1="' + y(top * f) + '" y2="' + y(top * f) + '" class="grid"/>').join("");
  const goal = target == null ? "" : '<line x1="' + pad + '" x2="' + (w - pad) + '" y1="' + y(target) + '" y2="' + y(target) + '" class="target"/><text x="' + (w - pad) + '" y="' + (y(target) - 6) + '" text-anchor="end" class="axis">Mục tiêu ' + target + "</text>";
  const ticks = labels ? labels.map((l, i) => '<text x="' + x(i) + '" y="' + (h - 4) + '" text-anchor="middle" class="axis">' + l + "</text>").join("") : "";
  const fill = area ? '<path d="' + path + "L" + x(values.length - 1) + " " + (h - pad) + "L" + pad + " " + (h - pad) + 'Z" fill="' + color + '" opacity=".14"/>' : "";
  const dots = values.map((v, i) => '<circle cx="' + x(i) + '" cy="' + y(v) + '" r="3" fill="' + color + '"/>').join("");
  return '<svg class="chart" viewBox="0 0 ' + w + " " + h + '" aria-hidden="true">' + grid + goal + fill + '<path d="' + path + '" fill="none" stroke="' + color + '" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>' + dots + ticks + "</svg>";
}

let panelCount = 0;
function panel(title, body, {src = "", cls = "", sub = ""} = {}) {
  const hid = "panel-" + (++panelCount);
  return '<section class="panel raised ' + cls + '" data-panel aria-labelledby="' + hid + '">' +
    '<header class="panel-head"><div><h2 id="' + hid + '">' + title + "</h2>" + (sub ? '<p class="sub">' + sub + "</p>" : "") + "</div><div class=\"tags\">" + src + "</div></header>" +
    '<div class="panel-body">' + body + '</div><div class="state-box" hidden></div></section>';
}

/* ---------- D1 · Trung tâm điều hành ---------- */
function d1() {
  const k = data.d1.kpi.map(x => '<div class="kpi raised"><span class="kpi-icon pressed">' + icon(x.icon) + '</span><div><p>' + x.label + " " + srcTag("DEMO") + '</p><p class="kpi-value mono">' + x.value + ' <small>' + x.unit + '</small></p></div><span class="delta ' + x.dir + ' mono">' + (x.dir === "up" ? "▲" : x.dir === "down" ? "▼" : "■") + " " + x.delta + "</span></div>").join("");
  const alerts = data.d1.alerts.map(a => '<li class="alert raised" data-p="' + a.p + '"><span class="kpi-icon pressed">' + icon(a.icon) + '</span><div><b>' + a.title + "</b><small>" + a.meta + "</small></div>" + badge(a.p) + "</li>").join("");
  return '<div class="grid d1">' +
    panel("Bản đồ nhiệt mạng", '<div class="map-well well">' + mapSvg({label:"Bản đồ nhiệt mạng mô phỏng, trục G–H–I ùn tắc"}) + "</div>" + legend(), {src: srcTag("RECORDED REPLAY") + srcTag("UNAVAILABLE", "Toàn thành phố UNAVAILABLE"), cls:"span-map", sub:data.network.scope + " · " + data.clock}) +
    '<div class="stack">' + panel("Chỉ số chính", '<div class="kpis">' + k + "</div>", {src: srcTag("DEMO")}) +
    panel("Hàng chờ cảnh báo", '<ol class="alerts">' + alerts + "</ol>", {src: srcTag("DEMO"), sub:"Sắp theo cấp ưu tiên P0 → P4"}) + "</div></div>";
}

/* ---------- D2 · Giám sát nút ---------- */
function d2() {
  const d = data.d2;
  const maxQ = Math.max(...d.phases.map(p => p.queue));
  const bars = d.phases.map((p, i) => '<div class="bar-row' + (i + 1 === d.phase ? " active" : "") + '"><span>' + p.name + '</span><div class="bar-track pressed"><div class="bar" style="--w:' + (p.queue / maxQ * 100) + '%"></div></div><span class="mono">' + p.queue + " xe</span></div>").join("");
  const ringPct = d.remaining / d.phases[d.phase - 1].green;
  const ring = '<div class="signal-ring raised"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="50" class="ring-track"/><circle cx="60" cy="60" r="50" class="ring-val" style="--p:' + ringPct + '"/></svg><div><small>Pha ' + d.phase + ' · xanh</small><span class="mono big">' + d.remaining + '</span><small>giây còn lại</small></div></div>';
  return '<div class="grid d2">' +
    panel("Camera và nhận dạng", '<div class="camera state-box"><span class="camera-art" aria-hidden="true">' + icon("sensor") + '</span><b>Camera live UNAVAILABLE</b><span>Phase 04 chưa có luồng camera. Khung nhận dạng sẽ đặt tại đây: hộp quanh phương tiện, loại xe, hướng đi.</span></div>', {src: srcTag("UNAVAILABLE"), sub:d.junction}) +
    panel("Tín hiệu hiện tại", ring + '<p class="sub center">Chu kỳ 82 s · trạng thái đèn xác nhận từ trace</p>', {src: srcTag("RECORDED REPLAY")}) +
    panel("Hàng chờ theo pha", '<div class="bars">' + bars + '</div><div class="chart-well well">' + lineChart(d.trace, {w:760, h:150, color:"var(--color-traffic-congested-hex)"}) + '<small class="sub">Hàng chờ pha 2 trong 12 chu kỳ gần nhất</small></div>', {src: srcTag("DEMO", "DEMO · queue live UNAVAILABLE"), cls:"span-2"}) +
    panel("Đề xuất AI", '<div class="ai-card pressed"><p class="ai-label">' + icon("recommendation") + ' Gợi ý · người vận hành quyết định</p><h3>' + d.suggestion.title + '</h3><p><b>Lý do:</b> ' + d.suggestion.reason + '</p><p class="sub">Tin cậy <span class="mono">' + d.suggestion.confidence + "</span> · Nguồn: " + d.suggestion.source + '</p></div><div class="actions"><button class="primary" type="button" id="simulate">Mô phỏng trước</button><button type="button" disabled aria-describedby="apply-why">' + icon("lock") + ' Áp dụng</button></div><p class="sub" id="apply-why">Áp dụng ngoài mô phỏng bị khóa trong phạm vi nghiên cứu.</p><p class="sub" id="sim-status" role="status"></p>', {src: srcTag("DEMO")}) +
    "</div>";
}

/* ---------- D3 · Làn ưu tiên động (DPLA) ---------- */
function d3() {
  const d = data.d3;
  const cells = Array.from({length: d.segments}, (_, i) => {
    const on = i + 1 >= d.activeFrom && i + 1 <= d.activeTo;
    return '<span class="seg' + (on ? " on" : "") + '" title="Đoạn ' + (i + 1) + (on ? " · ưu tiên" : "") + '"></span>';
  }).join("");
  const log = d.log.map(r => "<tr><td class='mono'>" + r[0] + "</td><td>" + r[1] + "</td><td>" + r[2] + "</td></tr>").join("");
  return '<div class="grid d3">' +
    panel("Strip map trục 48 đoạn", '<div class="strip well"><div class="lane-label">Làn 1</div><div class="lane">' + cells.replace(/ on/g, "") + '</div><div class="lane-label">Làn 2</div><div class="lane">' + cells.replace(/ on/g, "") + '</div><div class="lane-label prio">Làn ưu tiên</div><div class="lane priority">' + cells + '</div><div class="scale mono"><span>1</span><span>12</span><span>24</span><span>36</span><span>48</span></div></div><p class="sub">Đoạn ' + d.activeFrom + "–" + d.activeTo + " đang dành cho xe ưu tiên. Nhịp sọc tím giúp đọc được cả khi không phân biệt màu.</p>", {src: srcTag("DEMO", "DPLA fixture · tổng hợp") + srcTag("BLOCKED", "Văn Thánh BLOCKED"), cls:"span-2", sub:d.corridor}) +
    panel("Đếm ngược", '<div class="countdown raised"><span class="mono big">' + d.countdown + '</span><small>giây đến khi trả làn</small></div>', {src: srcTag("DEMO")}) +
    panel("Dự báo và tỷ lệ", '<div class="duo"><div class="mini raised"><small>V/C dự báo H15</small><span class="mono mid">' + d.vcForecast + '</span></div><div class="mini raised"><small>Tỷ lệ thời gian ưu tiên</small><span class="mono mid">' + d.ratio + "</span></div></div>", {src: srcTag("DEMO")}) +
    panel("Nhật ký quyết định", '<div class="table-well well"><table><thead><tr><th>Thời điểm</th><th>Sự kiện</th><th>Lý do</th></tr></thead><tbody>' + log + "</tbody></table></div>", {src: srcTag("DEMO"), cls:"span-2"}) +
    "</div>";
}

/* ---------- D4 · Phòng thí nghiệm kịch bản ---------- */
function d4() {
  const d = data.d4;
  const deltas = d.compare.map(c => '<div class="delta-card raised"><small>' + c.label + '</small><p class="mono"><span class="muted">' + c.a + "</span> → " + c.b + '</p><span class="delta ' + (c.good ? "good" : "bad") + ' mono">' + (c.delta.startsWith("-") ? "▼ " : "▲ ") + c.delta + (c.good ? " tốt hơn" : " kém hơn") + "</span></div>").join("");
  const pane = (t, o, tag) => '<div class="pane"><div class="pane-head"><b>' + t + "</b>" + tag + '</div><div class="map-well well">' + mapSvg({override:o, heat:false, focus:"h", label:t}) + "</div></div>";
  return '<div class="grid d4">' +
    panel("So sánh cùng mạng, seed và tải", '<div class="panes">' + pane("Hiện tại (A)", {}, srcTag("RECORDED REPLAY")) + pane("Kịch bản (B)", d.edgesB, srcTag("DEMO")) + '</div><div class="state-box three-d">' + icon("digital-twin") + "<b>Khung 3D đồng bộ 45° UNAVAILABLE</b><span>Digital Twin 3D chạy ở /ui/twin/ khi mở qua backend; ở đây là hai bản đồ 2D.</span></div>", {src: srcTag("DEMO"), cls:"span-2", sub:d.scenario}) +
    panel("Timeline chung", '<label class="timeline">Thời điểm mô phỏng <span class="mono" id="t-out">08:15</span><input id="t" type="range" min="0" max="60" value="15" aria-valuetext="08:15"></label><div class="segmented" role="group" aria-label="Tốc độ phát lại"><button type="button" aria-pressed="true">1×</button><button type="button" aria-pressed="false">4×</button><button type="button" aria-pressed="false">16×</button></div>', {src: srcTag("RECORDED REPLAY")}) +
    panel("Chênh lệch KPI", '<div class="deltas">' + deltas + "</div>", {src: srcTag("DEMO"), sub:"Mũi tên chỉ hướng thay đổi, chữ nói tốt hay kém"}) +
    "</div>";
}

/* ---------- D5 · Báo cáo KPI nghiên cứu (nền sáng) ---------- */
function d5() {
  const d = data.d5;
  const k = d.kpi.map(x => '<div class="kpi raised"><div><p>' + x.label + " " + srcTag("DEMO") + '</p><p class="kpi-value mono">' + x.value + "<small>" + x.unit + '</small></p><small class="muted">' + x.target + "</small></div></div>").join("");
  const weeks = d.weeks.map((_, i) => "T" + (i + 1));
  return '<div class="grid d5">' +
    '<div class="kpis row span-3">' + k + "</div>" +
    panel("Giảm thời gian trễ theo tuần", '<div class="chart-well well">' + lineChart(d.weeks, {w:860, h:300, max:18, target:d.target, labels:weeks}) + "</div>", {src: srcTag("DEMO", "DEMO · chuỗi tuần UNAVAILABLE"), cls:"span-2", sub:"12 tuần, % so với kịch bản gốc"}) +
    panel("Tiến độ năm", '<div class="progress-ring raised"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="50" class="ring-track"/><circle cx="60" cy="60" r="50" class="ring-val" style="--p:' + d.yearProgress / 100 + '"/></svg><div><span class="mono big">' + d.yearProgress + '%</span><small>kế hoạch năm</small></div></div>', {src: srcTag("DEMO", "DEMO · mục tiêu năm UNAVAILABLE")}) +
    panel("Bản đồ cải thiện", '<div class="map-well well small-map">' + mapSvg({override:data.d4.edgesB, heat:false, label:"Bản đồ nhỏ các đoạn cải thiện"}) + "</div>", {src: srcTag("DEMO")}) +
    panel("Tóm tắt AI", "<ol class='summary'>" + d.summary.map(s => "<li>" + s + "</li>").join("") + "</ol><p class='sub'>Ba câu tóm tắt chưa được xác minh. Cần người duyệt trước khi đưa vào báo cáo.</p>", {src: srcTag("DEMO", "DEMO · chưa xác minh"), cls:"span-2"}) +
    "</div>";
}

const VIEWS = [
  {id:"d1", icon:"traffic-congested", short:"Điều hành", eyebrow:"D1 · Trung tâm điều hành", title:"Thành phố đang ổn không?", question:"Toàn cảnh mạng, chỉ số chính và cảnh báo cần xử lý", render:d1},
  {id:"d2", icon:"signal", short:"Nút giao", eyebrow:"D2 · Giám sát nút", title:"Nút này cần can thiệp gì?", question:"Tín hiệu, hàng chờ theo pha và đề xuất có lý do", render:d2},
  {id:"d3", icon:"priority-lane", short:"Làn ưu tiên", eyebrow:"D3 · Làn ưu tiên động", title:"Làn nào ưu tiên, vì sao?", question:"Trạng thái làn, đếm ngược, dự báo và nhật ký quyết định", render:d3},
  {id:"d4", icon:"digital-twin", short:"Kịch bản", eyebrow:"D4 · Phòng thí nghiệm kịch bản", title:"Nếu làm X thì sao?", question:"So sánh hiện tại và kịch bản trên cùng mạng, seed và tải", render:d4},
  {id:"d5", icon:"data-quality", short:"KPI", eyebrow:"D5 · Báo cáo nghiên cứu", title:"Có đạt mục tiêu không?", question:"Chỉ số tổng hợp, xu hướng 12 tuần và tóm tắt", render:d5, theme:"light"}
];

const STATES = {
  loading:["Đang tải", "Đang đọc bản ghi mô phỏng…"], empty:["Chưa có dữ liệu", "Chưa chọn bản ghi hoặc khung thời gian trống."],
  error:["Không đọc được dữ liệu", "Thử lại hoặc chọn bản ghi khác. Mã lỗi hiển thị trong nhật ký."], offline:["Mất kết nối", "Không kết nối được backend cục bộ. Đang giữ dữ liệu lần cuối."],
  unavailable:["Không khả dụng", "Nguồn dữ liệu này chưa có trong Phase 04."], blocked:["Bị chặn", "Nằm ngoài phạm vi nghiên cứu đã duyệt."]
};
function applyState(state) {
  document.querySelectorAll("[data-panel]").forEach(p => {
    const box = p.querySelector(":scope > .state-box"), body = p.querySelector(":scope > .panel-body");
    const on = state !== "ready";
    body.hidden = on; box.hidden = !on;
    if (on) box.innerHTML = "<b>" + STATES[state][0] + "</b><span>" + STATES[state][1] + "</span>";
    p.setAttribute("aria-busy", String(state === "loading"));
  });
}

let userTheme = null;
function show(id, focus) {
  const v = VIEWS.find(x => x.id === id) || VIEWS[0];
  root.dataset.theme = userTheme || v.theme || "dark";
  $("theme").setAttribute("aria-pressed", String(root.dataset.theme === "light"));
  $("eyebrow").textContent = v.eyebrow; $("title").textContent = v.title; $("question").textContent = v.question;
  const live = window.LIVE?.active;
  $("chips").innerHTML = live
    ? '<span class="chip pressed">' + icon("junction") + window.LIVE.network + '</span><span class="chip pressed mono">' + window.LIVE.runId + "</span>"
    : '<span class="chip pressed">' + icon("junction") + data.network.scope + '</span><span class="chip pressed mono">' + data.clock + '</span><span class="chip pressed mono">' + data.run + "</span>";
  panelCount = 0;
  $("view").innerHTML = window.liveView?.(v.id) || v.render();
  window.liveAfter?.(v.id);
  $("view").dataset.view = v.id;
  document.querySelectorAll(".dock-btn[data-view]").forEach(b => b.setAttribute("aria-current", String(b.dataset.view === v.id)));
  applyState($("data-state").value);
  wire();
  if (focus) $("title").focus();
}
function wire() {
  $("simulate")?.addEventListener("click", () => { $("sim-status").textContent = "Đã đưa vào hàng chờ mô phỏng (DEMO). Kết quả mở ở D4."; });
  const t = $("t");
  t?.addEventListener("input", () => { const m = 8 * 60 + Number(t.value); const s = String(Math.floor(m / 60)).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0"); $("t-out").textContent = s; t.setAttribute("aria-valuetext", s); });
  document.querySelectorAll(".segmented").forEach(g => g.addEventListener("click", e => { const b = e.target.closest("button"); if (b) g.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", String(x === b))); }));
}

$("dock").innerHTML = VIEWS.map(v => '<a class="dock-btn" href="#' + v.id + '" data-view="' + v.id + '" title="' + v.eyebrow + '">' + icon(v.icon) + '<span>' + v.id.toUpperCase() + "</span><span class='sr'> · " + v.short + "</span></a>").join("");
$("theme").addEventListener("click", () => { userTheme = root.dataset.theme === "dark" ? "light" : "dark"; show(location.hash.slice(1)); });
$("data-state").addEventListener("change", e => applyState(e.target.value));
addEventListener("hashchange", () => { userTheme = null; show(location.hash.slice(1), true); });
show(location.hash.slice(1) || "d1");
