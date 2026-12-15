"use strict";
/* Live mode for the Citizen App: served by the Phase 04 backend at /ui/citizen-app/, each screen gets a
   "Dữ liệu thật" card fed by the real API (mock identity, routing, departure, CMS, DPLA, safety events).
   Opened as a file or without the backend, nothing here runs and screens keep DEMO data. */
(() => {
  const API = window.HCMCLive;
  const esc = t => String(t ?? "—").replace(/[&<>"]/g, c => ({"&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;"}[c]));
  const tag = (s, t) => '<span class="src-tag" data-src="' + s + '">' + (t || s) + "</span>";
  const hhmm = s => s == null ? "—" : String(Math.floor(s / 3600)).padStart(2, "0") + ":" + String(Math.floor(s % 3600 / 60)).padStart(2, "0");
  const min = s => s == null ? "—" : (s / 60).toLocaleString("vi-VN", {maximumFractionDigits:1}) + " phút";
  const err = e => tag("UNAVAILABLE", esc(e.code || e.message));
  const ctx = {};
  const APP_MODE = document.body.dataset.mode === "app";
  const CATEGORY = {congestion:"Ùn tắc", minor_crash:"Va chạm nhẹ", flooding:"Ngập", signal_fault:"Đèn hỏng", obstruction:"Chắn đường", other:"Khác"};
  const STATUS = {RECEIVED:"Đã nhận", ACKNOWLEDGED:"Đã tiếp nhận", DISMISSED:"Đã bỏ qua"};

  function card(screen, title, src) {
    const body = document.querySelector("#" + screen + " .screen-body");
    if (!body) return null;
    let box = body.querySelector(".live-card");
    if (!box) { box = document.createElement("section"); box.className = "card live-card pressed"; body.prepend(box); }
    box.innerHTML = '<div class="card-head"><b>' + title + "</b>" + (src || tag("LIVE SIMULATION", "API thật")) + '</div><div class="live-body"><p class="small muted">Đang gọi backend…</p></div>';
    return box.querySelector(".live-body");
  }

  async function latestRun(network) {
    const runs = await API.runs(30);
    const done = runs.find(r => r.network_id === network && r.state === "COMPLETED");
    return done ? done.run_id : (network === "dpla-lab-v1" ? "archive-fixture" : "archive-unified");
  }

  async function sessionView(el) {
    const s = await API.session();
    el.innerHTML = s.mode === "MOCK"
      ? '<p class="small">Phiên <b class="mono">' + esc(s.alias) + "</b> · hết hạn " + new Date(s.expires_utc_s * 1000).toLocaleTimeString("vi-VN") + "</p><p class='small'>Đồng thuận: " + (s.consents.length ? s.consents.map(c => "<b>" + esc(c.scope || c) + "</b>").join(", ") : "chưa có") + "</p>"
      : '<p class="small">Chế độ khách · không có phiên mock.</p>';
    return s;
  }

  async function c1() {
    const el = card("c1", "Phiên mock thật (/v1/mock)");
    await sessionView(el);
    const [go, guest] = document.querySelectorAll("#c1 .screen-body > button");
    go.onclick = async () => {
      try {
        await API.login(900);
        const scopes = [["c1-trip", "schedule"], ["c1-attr", "priority"], ["c1-loc", "accessibility"]].filter(([id]) => document.getElementById(id).checked).map(x => x[1]);
        if (scopes.length) await API.consent(scopes, 300);
        await sessionView(el); refreshPrivacy(); refreshReports();
        if (APP_MODE) location.hash = "#c2";
      } catch (e) { el.innerHTML = err(e); }
    };
    guest.onclick = async () => {
      try { await API.logout(); } catch { /* already guest */ }
      await sessionView(el); refreshPrivacy(); refreshReports();
      if (APP_MODE) location.hash = "#c2";
    };
    document.querySelector('label[for="c1-loc"] b').textContent = "Nhu cầu tiếp cận";
    document.querySelector('label[for="c1-loc"]').nextElementSibling.textContent = "Scope accessibility: chỉ gửi nhãn tối giản. Không thu GPS thật.";
    document.getElementById("c1-loc").checked = false;
  }

  async function c2() {
    const el = card("c2", "Trạng thái hệ thống thật");
    const [r, cat] = await Promise.all([API.ready(), API.catalog()]);
    const ok = cat.scenarios.filter(s => s.available).length;
    el.innerHTML = '<p class="small">Backend <b>' + esc(r.status) + "</b> · SUMO " + (r.checks.sumo ? "có" : "thiếu") + " · mô hình dự báo " + (r.checks.forecast_registry ? "có" : "thiếu") +
      "</p><p class='small'>" + ok + "/" + cat.scenarios.length + " kịch bản sẵn sàng · cập nhật " + new Date().toLocaleTimeString("vi-VN") + "</p>";
    const body = document.querySelector("#c2 .screen-body");
    if (body && window.HCMCCameras && !document.getElementById("c2-cams")) {
      const sec = document.createElement("section");
      sec.className = "card pressed";
      sec.innerHTML = '<div class="card-head"><b>Camera quanh Văn Thánh</b>' + tag("OBSERVED", "OBSERVED · camera công khai") + '</div><div id="c2-cams"><p class="small muted">Đang tải…</p></div>';
      body.append(sec);  // after the resident's own trip, not before it
      window.HCMCCameras.mount(document.getElementById("c2-cams"), {max: 1, compact: true, more: "../dashboard/#d2"});
    }
  }

  async function c3() {
    const el = card("c3", "Định tuyến thật (/v1/routing, /v1/departures)", tag("RECORDED REPLAY", "Mạng Văn Thánh V2"));
    const geo = await API.map("van-thanh-v2");
    ctx.sha = geo.network_sha256;
    const ends = geo.features.map(f => {
      const c = f.geometry.coordinates;
      return {id:f.id, x:c[0][0] + c[c.length - 1][0], y:c[0][1] + c[c.length - 1][1]};
    }).filter(f => !f.id.startsWith(":"));
    ends.sort((a, b) => (a.x + a.y) - (b.x + b.y));
    const pick = (list, k) => list[Math.floor(k * (list.length - 1))].id;
    const sel = (id, v) => '<select id="' + id + '">' + ends.filter((_, i) => i % Math.max(1, Math.floor(ends.length / 40)) === 0).map(e => '<option' + (e.id === v ? " selected" : "") + ">" + esc(e.id) + "</option>").join("") + "</select>";
    el.innerHTML = '<div class="live-form"><label>Điểm đi ' + sel("r-o", pick(ends, .1)) + "</label><label>Điểm đến " + sel("r-d", pick(ends, .9)) + '</label><label>Phương tiện <select id="r-v"><option value="motorcycle">Xe máy</option><option value="car">Ô tô</option><option value="bus">Xe buýt</option></select></label></div><button class="primary wide" id="r-go" type="button">Tìm tuyến thật</button><div id="r-out"></div>';
    document.getElementById("r-go").onclick = async () => {
      const out = document.getElementById("r-out");
      out.innerHTML = "<p class='small muted'>Đang tính…</p>";
      const depart = 27600 + Number(document.getElementById("c3-shift").value) * 60;
      try {
        const q = {network_id:"van-thanh-v2", network_sha256:ctx.sha, origin_edge:document.getElementById("r-o").value, destination_edge:document.getElementById("r-d").value, vehicle_type:document.getElementById("r-v").value, departure_s:depart};
        const res = await Promise.all(["fastest", "reliable", "greenest"].map(p => API.routing({...q, preference:p}).catch(e => ({error:e}))));
        const names = {fastest:"Nhanh nhất", reliable:"Ổn định nhất", greenest:"Xanh nhất"};
        const fast = res[0];
        out.innerHTML = Object.keys(names).map((p, i) => {
          const r = res[i];
          if (r.error) return '<p class="small"><b>' + names[p] + "</b> " + err(r.error) + "</p>";
          const o = (r.options || {})[p] || {}, route = r.routes.find(x => x.route_id === (o.route_id || r.selected_route_id));
          return '<p class="small"><b>' + names[p] + "</b> " + (route ? min(route.eta_s) + " · " + (route.distance_m / 1000).toLocaleString("vi-VN", {maximumFractionDigits:1}) + " km · " + route.edges.length + " đoạn · " + esc(route.estimate_source) : tag(o.status === "BLOCKED" ? "BLOCKED" : "UNAVAILABLE", esc(o.reason || o.status || "NO_ROUTE"))) + "</p>";
        }).join("") + "<p class='small muted'>Khoảng dao động ETA: " + (fast.eta_interval_s == null ? "UNAVAILABLE" : fast.eta_interval_s) + "</p>";
        const route = fast.routes?.find(x => x.route_id === fast.selected_route_id) || fast.routes?.[0];
        if (route) {
          try {
            const d = await API.departures({network_id:"van-thanh-v2", network_sha256:ctx.sha, original_route:route.edges.slice(0, 200), vehicle_type:q.vehicle_type,
              original_departure_s:depart, earliest_s:depart - 1800, latest_s:depart + 1800, as_of_s:depart - 1800, mode:"D3", opted_in:true});
            out.insertAdjacentHTML("beforeend", '<p class="small"><b>Giờ đi đề xuất</b> ' + hhmm(d.recommended_departure_s) + " (gốc " + hhmm(d.original_departure_s) + ", lệch " + Math.round((d.shift_s || 0) / 60) + " phút) · " + esc(d.status) + (d.reason ? " · " + esc(d.reason) : "") + " · đồng thuận lịch trình: " + (d.consent_applied ? "có" : "không") + "</p>");
          } catch (e) { out.insertAdjacentHTML("beforeend", '<p class="small"><b>Giờ đi</b> ' + err(e) + "</p>"); }
        }
      } catch (e) { out.innerHTML = err(e); }
    };
  }

  async function c4() {
    const el = card("c4", "Trạng thái làn thật (DPLA fixture)", tag("RECORDED REPLAY", "Mạng tổng hợp"));
    const run = await latestRun("dpla-lab-v1");
    const r = await API.dpla(run);
    el.innerHTML = r.status === "AVAILABLE"
      ? '<p class="small">Bản ghi <span class="mono">' + esc(run) + "</span></p><p class='lg'>" + esc(r.state.state || JSON.stringify(r.state)) + "</p><p class='small'>Làn " + esc(r.state.lane_id) + " · xác minh " + (r.state.verified ? "có" : "không") + "</p>"
      : '<p class="small">' + tag("UNAVAILABLE", esc(r.reason)) + " · " + esc(run) + "</p>";
  }

  async function c6() {
    const el = card("c6", "Sự kiện an toàn thật", tag("RECORDED REPLAY", "Mô phỏng"));
    const run = await latestRun("van-thanh-v2");
    const ev = await API.replayAll(run, "safety_event", 12, 50);
    el.innerHTML = ev.length
      ? ev.slice(0, 4).map(e => '<p class="small"><b>' + esc(e.payload.code) + "</b> · t = " + e.sim_time_s + " s" + (e.payload.failed_closed ? " · đã khóa an toàn" : "") + "</p>").join("") + "<p class='small muted'>" + esc(run) + "</p>"
      : '<p class="small">Bản ghi <span class="mono">' + esc(run) + "</span> không có safety_event.</p>";
  }

  async function c7() {
    const el = card("c7", "CMS nghiên cứu thật", tag("RECORDED REPLAY", "SYNTHETIC"));
    const run = await latestRun("dpla-lab-v1");
    const r = await API.cms(run);
    el.innerHTML = r.status === "UNAVAILABLE"
      ? '<p class="small">' + tag("UNAVAILABLE", esc(r.reason)) + " · " + esc(run) + "</p>"
      : '<p class="small">' + r.trip_count + " chuyến · độ phủ " + Math.round((r.coverage || 0) * 100) + "% · xung đột " + Math.round((r.conflict_rate || 0) * 100) + "%</p><p class='small'>Phân tầng: " + Object.entries(r.tier_counts).map(([k, v]) => "<b>" + esc(k) + "</b> " + v).join(" · ") + "</p><p class='small muted'>" + esc(r.policy_version) + " · " + esc(run) + "</p>";
  }

  async function refreshPrivacy() {
    const el = card("c8", "Phiên và đồng thuận thật");
    const s = await sessionView(el);
    if (s.mode === "MOCK") {
      el.insertAdjacentHTML("beforeend", '<button class="wide" id="p-revoke" type="button">Thu hồi mọi đồng thuận</button>');
      document.getElementById("p-revoke").onclick = async () => { try { await API.revoke(); await refreshPrivacy(); } catch (e) { el.innerHTML = err(e); } };
    }
  }

  async function refreshReports() {
    const el = document.querySelector("#c10 .live-body");
    if (!el) return;
    const [s, r] = await Promise.all([API.session(), API.incidents()]);
    const mine = s.mode === "MOCK" ? r.incidents.filter(x => x.alias === s.alias) : [];
    el.innerHTML = s.mode !== "MOCK"
      ? '<p class="small">Cần phiên mock để gửi. <a href="#c1">Đăng nhập ở C1</a>.</p>'
      : mine.length
        ? '<ol class="reports">' + mine.slice(0, 5).map(x => "<li><b>" + esc(CATEGORY[x.category] || x.category) + "</b> · " + esc(x.edge_id || "không rõ vị trí") + " · <span class='state on'>" + esc(STATUS[x.status] || x.status) + "</span><small class='mono'>" + esc(x.incident_id) + " · " + new Date(x.created_utc_s * 1000).toLocaleTimeString("vi-VN") + "</small></li>").join("") + "</ol>"
        : '<p class="small">Phiên <b class="mono">' + esc(s.alias) + "</b> chưa gửi phản ánh nào.</p>";
  }

  async function c10() {
    card("c10", "Phản ánh của bạn (/v1/mock/incidents)", tag("LIVE SIMULATION", "API thật · MOCK"));
    const send = document.getElementById("c10-send"), why = document.getElementById("c10-why"), loc = document.getElementById("c10-loc");
    let network = null;
    for (const n of ["van-thanh-v2", "dpla-lab-v1"]) {
      try {
        const geo = await API.map(n);
        const ids = geo.features.map(f => f.id).filter(id => !id.startsWith(":"));
        const step = Math.max(1, Math.floor(ids.length / 40));
        loc.innerHTML = '<select id="c10-edge" aria-label="Đoạn đường">' + ids.filter((_, i) => i % step === 0).map(id => "<option>" + esc(id) + "</option>").join("") + "</select><span class='net mono'>" + esc(n) + "</span>";
        network = n;
        loc.closest(".loc").querySelector(".src-tag")?.replaceWith(Object.assign(document.createElement("span"), {className: "src-tag", textContent: n === "van-thanh-v2" ? "Mạng OSM" : "Mạng tổng hợp"}));
        break;
      } catch { /* try next network */ }
    }
    if (!network) loc.textContent = "Mạng chưa có trên máy này · gửi không kèm vị trí";
    send.disabled = false;
    why.textContent = "Phản ánh lưu trong backend cục bộ, hiện trên Dashboard D3. Không chuyển cho cơ quan nào.";
    send.onclick = async () => {
      const cat = document.querySelector("#c10 .type.on")?.dataset.cat || "other";
      const edge = document.getElementById("c10-edge")?.value || null;
      send.disabled = true;
      try {
        const r = await API.report({category: cat, network_id: network, edge_id: edge, note: document.getElementById("c10-note").value});
        why.textContent = "Đã gửi " + r.incident_id + " lúc " + new Date(r.created_utc_s * 1000).toLocaleTimeString("vi-VN") + ". Trạng thái: " + (STATUS[r.status] || r.status) + ".";
        document.getElementById("c10-note").value = "";
      } catch (e) {
        why.textContent = e.code === "MOCK_SESSION_REQUIRED" ? "Cần phiên mock: mở C1 và bấm Tiếp tục." : e.code === "PII_NOT_ALLOWED" ? "Mô tả có vẻ chứa số điện thoại, email hoặc số giấy tờ. Hãy xóa rồi gửi lại." : "Không gửi được: " + (e.code || e.message);
      }
      send.disabled = false;
      refreshReports();
    };
    await refreshReports();
  }

  async function run(name, fn) {
    try { await fn(); } catch (e) {
      const el = document.querySelector("#" + name + " .live-body");
      if (el) el.innerHTML = err(e);
    }
  }

  API.online().then(on => {
    if (!on) return;
    document.documentElement.dataset.live = "true";
    const badge = document.getElementById("live-state");
    if (badge) { badge.hidden = false; badge.textContent = "Đã nối backend thật · 127.0.0.1"; }
    addEventListener("hashchange", () => { if (location.hash === "#c10") refreshReports().catch(() => {}); });
    [["c1", c1], ["c2", c2], ["c3", c3], ["c4", c4], ["c6", c6], ["c7", c7], ["c8", refreshPrivacy], ["c10", c10]].forEach(([n, f]) => run(n, f));
  });
})();
