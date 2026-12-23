"use strict";
/* Phase 07 system home: health of the local stack, links to every app, and Research Defense mode,
   which runs a paired comparison with real SUMO through POST /v1/runs and opens the evidence. */
(() => {
  const API = window.HCMCLive;
  const $ = id => document.getElementById(id);
  const esc = t => String(t ?? "—").replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
  const fmt = v => typeof v === "number" ? v.toLocaleString("vi-VN", {maximumFractionDigits: 1}) : esc(v);
  const CHECK = {database: "Cơ sở dữ liệu", worker_supervisor: "Worker SUMO", sumo: "SUMO", v2_network: "Mạng Văn Thánh V2",
    fixture_network: "Mạng fixture DPLA", forecast_registry: "Mô hình dự báo", departure_reference: "Tham chiếu giờ đi"};
  const PAIRS = [
    {id: "v2-routing", label: "S0 so với S2 định tuyến (Văn Thánh V2)", a: "S0", b: "S2-ROUTING-PILOT", network: "van-thanh-v2", load: "pilot", fb: "h5"},
    {id: "v2-signal", label: "S0 so với S1 điều khiển tín hiệu (V2)", a: "S0", b: "S1-SINGLE", network: "van-thanh-v2", load: "pilot", fb: "off"},
    {id: "fx-full", label: "S0 so với S3 đầy đủ (fixture DPLA)", a: "S0-FIXTURE", b: "S3-FIXTURE", network: "dpla-lab-v1", load: "peak", fb: "off"},
    {id: "fx-dpla", label: "S2 so với S3: tác động DPLA (fixture)", a: "S2-FIXTURE", b: "S3-FIXTURE", network: "dpla-lab-v1", load: "peak", fb: "off"}
  ];
  const sleep = ms => new Promise(r => setTimeout(r, ms));

  async function health() {
    try {
      const r = await API.ready();
      const el = $("health");
      el.dataset.src = r.status === "READY" ? "LIVE SIMULATION" : "UNAVAILABLE";
      el.textContent = "Backend " + r.status;
      $("checks").innerHTML = Object.entries(r.checks).map(([k, v]) => '<li class="' + (v ? "ok" : "no") + '">' + esc(CHECK[k] || k) + "</li>").join("");
    } catch (e) { $("health").textContent = "Backend không phản hồi: " + (e.code || e.message); }
  }

  async function pairs() {
    const cat = (await API.catalog()).scenarios;
    const ok = id => cat.find(s => s.scenario_id === id)?.available;
    const why = id => cat.find(s => s.scenario_id === id)?.reason;
    $("pair").innerHTML = PAIRS.map(p => {
      const avail = ok(p.a) && ok(p.b);
      return '<option value="' + p.id + '"' + (avail ? "" : " disabled") + ">" + esc(p.label) + (avail ? "" : " · " + esc(why(p.a) || why(p.b))) + "</option>";
    }).join("");
    const first = PAIRS.find(p => ok(p.a) && ok(p.b));
    if (first) { $("pair").value = first.id; $("go").disabled = false; } else $("pair").selectedIndex = 0;
  }

  async function recent() {
    const runs = await API.runs(10);
    $("runs").innerHTML = runs.length
      ? "<table><thead><tr><th>Kịch bản</th><th>Mạng</th><th>Trạng thái</th><th>Mã</th><th></th></tr></thead><tbody>" +
        runs.map(r => "<tr><td>" + esc(r.scenario_id) + "</td><td>" + esc(r.network_id) + "</td><td>" + esc(r.state) + "</td><td class='mono'>" + esc(r.run_id.slice(0, 14)) +
          "</td><td>" + (r.state === "COMPLETED" ? '<a href="twin/?run=' + encodeURIComponent(r.run_id) + '">Twin 3D</a>' : "") + "</td></tr>").join("") + "</tbody></table>"
      : "Chưa có lượt chạy.";
  }

  function step(text, done) {
    const li = document.createElement("li"); li.textContent = text; if (done) li.className = "done"; $("steps").append(li); return li;
  }

  async function waitDone(id, li, label) {
    for (;;) {
      const r = await API.run(id);
      li.textContent = label + ": " + r.state + (r.sim_time_s != null ? " · t = " + r.sim_time_s + " s" : "");
      if (API.TERMINAL.has(r.state)) { li.className = r.state === "COMPLETED" ? "done" : ""; return r; }
      await sleep(2000);
    }
  }

  async function defense() {
    const p = PAIRS.find(x => x.id === $("pair").value), seed = Number($("seed").value);
    $("go").disabled = true; $("steps").innerHTML = ""; $("result").innerHTML = "";
    try {
      const spec = (scenario, forecast) => ({scenario_id: scenario, network_id: p.network, seed, load: p.load, forecast, streaming: true});
      const a = await API.startRun(spec(p.a, "off"));
      const b = await API.startRun(spec(p.b, p.fb));
      step("Đã xếp hàng 2 lượt SUMO thật (seed " + seed + ", tải " + p.load + ")", true);
      const ra = await waitDone(a.run_id, step(p.a), p.a);
      const rb = await waitDone(b.run_id, step(p.b), p.b);
      if (ra.state !== "COMPLETED" || rb.state !== "COMPLETED") throw Object.assign(new Error("RUN_NOT_COMPLETED"), {code: (ra.reason || rb.reason || "RUN_NOT_COMPLETED")});
      const w = await API.twin("what-if", a.run_id, b.run_id);
      step("So sánh what-if: " + w.status, w.status === "AVAILABLE");
      const keys = [...new Set([...Object.keys(w.base?.kpi || {}), ...Object.keys(w.variant?.kpi || {})])].filter(k => typeof (w.base?.kpi || {})[k] === "number" && typeof (w.variant?.kpi || {})[k] === "number");
      const [ea, eb] = await Promise.all([API.get("/v1/runs/" + a.run_id + "/artifacts"), API.get("/v1/runs/" + b.run_id + "/artifacts")]);
      step("Bằng chứng: " + p.a + " " + ea.status + ", " + p.b + " " + eb.status, ea.status === "VERIFIED" && eb.status === "VERIFIED");
      const pct = d => d == null ? "—" : (d > 0 ? "+" : "") + fmt(d) + "%";
      const rows = (w.comparable || []).filter(r => r.status !== "UNAVAILABLE");
      const main = rows.length
        ? "<h3>Chỉ số chuẩn hóa</h3><table><thead><tr><th>Chỉ số</th><th>" + esc(p.a) + "</th><th>" + esc(p.b) + "</th><th>Thay đổi</th><th>Định nghĩa</th></tr></thead><tbody>" +
          rows.map(r => "<tr><td class='mono'>" + esc(r.metric) + " <small>(" + (r.direction === "lower" ? "thấp hơn tốt hơn" : "cao hơn tốt hơn") + ")</small></td><td class='mono'>" + fmt(r.base) + "</td><td class='mono'>" + fmt(r.variant) + "</td><td class='mono'>" + (r.status === "COMPARABLE" ? pct(r.change_pct) : "<span class='muted' title='Hai bên dùng định nghĩa khác nhau'>không so</span>") +
            "</td><td>" + (r.status === "COMPARABLE" ? "Cùng khóa <span class='mono'>" + esc(r.base_key) + "</span>" : "<b>Cần kiểm định nghĩa</b>: <span class='mono'>" + esc(r.base_key) + "</span> ↔ <span class='mono'>" + esc(r.variant_key) + "</span>") + "</td></tr>").join("") + "</tbody></table>"
        : "";
      const raw = keys.length
        ? "<details" + (rows.length ? "" : " open") + "><summary>Mọi chỉ số cùng tên (" + keys.length + ")</summary><table><thead><tr><th>Chỉ số</th><th>" + esc(p.a) + "</th><th>" + esc(p.b) + "</th><th>Thay đổi</th></tr></thead><tbody>" +
          keys.map(k => { const x = w.base.kpi[k], y = w.variant.kpi[k], d = x ? (y - x) / Math.abs(x) * 100 : null;
            return "<tr><td class='mono'>" + esc(k) + "</td><td class='mono'>" + fmt(x) + "</td><td class='mono'>" + fmt(y) + "</td><td class='mono'>" + pct(d) + "</td></tr>"; }).join("") + "</tbody></table></details>"
        : "";
      $("result").innerHTML = (main || raw ? main + raw : "<p class='muted'>Hai bản ghi không có chỉ số chung để so.</p>") +
        "<p class='muted'>Một cặp seed là minh họa, không phải kết luận thống kê. Kết quả bất lợi được giữ nguyên.</p>" +
        '<div class="links"><a href="twin/?run=' + encodeURIComponent(a.run_id) + '">Twin 3D: ' + esc(p.a) + '</a><a href="twin/?run=' + encodeURIComponent(b.run_id) + '">Twin 3D: ' + esc(p.b) + "</a>" +
        '<a href="/v1/runs/' + encodeURIComponent(a.run_id) + '/export">ZIP bằng chứng ' + esc(p.a) + '</a><a href="/v1/runs/' + encodeURIComponent(b.run_id) + '/export">ZIP bằng chứng ' + esc(p.b) + '</a><a href="dashboard/index.html#d4">Dashboard D4</a></div>';
    } catch (e) {
      step(e.code === "OPERATOR_ACCOUNT_REQUIRED" ? "Dừng: cần đăng nhập người điều hành ở Dashboard (máy trong mạng trường)" : "Dừng: " + (e.code || e.message));
    }
    $("go").disabled = false;
    recent();
  }

  API.online().then(async on => {
    if (!on) { $("health").textContent = "Mở trang qua backend: chạy START_BACKEND.bat rồi vào http://127.0.0.1:8000/ui/"; return; }
    await health(); await pairs(); await recent();
    $("go").addEventListener("click", defense);
  });
})();
