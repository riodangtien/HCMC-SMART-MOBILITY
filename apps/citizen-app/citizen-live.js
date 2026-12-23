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

  // the resident's usual trip: kept on this device, or in their account once signed in
  const TRIP_KEY = "hcmc.trip.v1";
  const trip = {
    get: () => { try { return JSON.parse(localStorage.getItem(TRIP_KEY)); } catch { return null; } },
    set: t => {
      localStorage.setItem(TRIP_KEY, JSON.stringify(t));
      if (ctx.me?.mode === "ACCOUNT") API.saveTrip(t).catch(() => {});
    },
    async pull() {  // the account copy wins, so the trip follows the resident to another device
      if (ctx.me?.mode !== "ACCOUNT") return;
      try { const r = await API.trip(); if (r.trip) localStorage.setItem(TRIP_KEY, JSON.stringify(r.trip)); } catch { /* keep local */ }
    },
  };

  // edges as places a resident can read: street name when the network has one, else the edge id
  async function places() {
    if (ctx.places) return ctx.places;
    const geo = ctx.geo = await API.map("van-thanh-v2");
    ctx.sha = geo.network_sha256;
    const all = geo.features.filter(f => !String(f.properties?.edge_id || f.id).startsWith(":"));
    const seen = new Map();
    for (const f of all) {
      const id = f.properties?.edge_id || f.id, name = f.properties?.name || "";
      const key = name || id;
      if (!seen.has(key)) seen.set(key, {id, name, label: name || id});
    }
    let list = [...seen.values()];
    const named = list.filter(p => p.name);
    list = named.length >= 8 ? named : list.filter((_, i) => i % Math.max(1, Math.floor(list.length / 60)) === 0);
    list.sort((a, b) => a.label.localeCompare(b.label, "vi"));
    ctx.places = {list, sha: geo.network_sha256, named: named.length >= 8};
    return ctx.places;
  }
  const placeName = id => ctx.places?.list.find(p => p.id === id)?.name || id;
  // calibrated ETA when there is one; otherwise the empty-road time, said as a lower bound
  const travel = route => route.eta_s != null ? min(route.eta_s)
    : route.free_flow_s != null ? "≥ " + min(route.free_flow_s) + " (đường thoáng)" : "—";
  const NO_ROUTE = "Không có đường đi giữa hai điểm này trong mạng Văn Thánh. Hãy chọn điểm khác.";
  const ADVICE_KEY = "hcmc.trip.advice";

  async function routeAndDeparture(t) {
    const q = {network_id:"van-thanh-v2", network_sha256:ctx.sha, origin_edge:t.o, destination_edge:t.d, vehicle_type:t.v, departure_s:t.depart, preference:"fastest"};
    const r = await API.routing(q);
    const route = r.routes?.find(x => x.route_id === r.selected_route_id) || r.routes?.[0];
    if (!route) throw Object.assign(new Error("NO_ROUTE"), {code: "NO_ROUTE"});
    let d = null;
    try {
      d = await API.departures({network_id:"van-thanh-v2", network_sha256:ctx.sha, original_route:route.edges.slice(0, 200), vehicle_type:t.v,
        original_departure_s:t.depart, earliest_s:t.depart - 1800, latest_s:t.depart + 1800, as_of_s:t.depart - 1800, mode:"D3", opted_in:true});
    } catch { /* departure advice is optional */ }
    return {route, d};
  }

  async function latestRun(network) {
    const runs = await API.runs(30);
    const done = runs.find(r => r.network_id === network && r.state === "COMPLETED");
    return done ? done.run_id : (network === "dpla-lab-v1" ? "archive-fixture" : "archive-unified");
  }

  const SIGNED = new Set(["MOCK", "ACCOUNT"]);
  async function sessionView(el) {
    const s = ctx.me = await API.session();
    if (s.mode === "ACCOUNT") {
      el.innerHTML = '<p class="small">Tài khoản <b>' + esc(s.username) + "</b> · " + (s.role === "operator" ? "người điều hành" : "người dân") +
        "</p><p class='small'>Đồng thuận: " + (s.consents.length ? s.consents.map(c => "<b>" + esc(c.scope || c) + "</b>").join(", ") : "chưa có") + "</p>";
      return s;
    }
    el.innerHTML = s.mode === "MOCK"
      ? '<p class="small">Phiên <b class="mono">' + esc(s.alias) + "</b> · hết hạn " + new Date(s.expires_utc_s * 1000).toLocaleTimeString("vi-VN") + "</p><p class='small'>Đồng thuận: " + (s.consents.length ? s.consents.map(c => "<b>" + esc(c.scope || c) + "</b>").join(", ") : "chưa có") + "</p>"
      : '<p class="small">Bạn chưa đăng nhập. Vẫn xem tuyến, cảnh báo, camera được; cần đăng nhập để lưu chuyến và gửi phản ánh.</p>';
    return s;
  }

  async function afterSignIn(el) {
    const scopes = [["c1-trip", "schedule"], ["c1-attr", "priority"], ["c1-loc", "accessibility"]].filter(([id]) => document.getElementById(id)?.checked).map(x => x[1]);
    if (scopes.length) await API.consent(scopes, 3600).catch(() => {});
    await sessionView(el); await trip.pull(); refreshPrivacy(); refreshReports(); homeTrip().catch(() => {});
    if (APP_MODE) location.hash = "#c2";
  }

  async function c1() {
    const el = card("c1", "Tài khoản", tag("LIVE SIMULATION", "Tài khoản hệ thống"));
    const me = await sessionView(el);
    const form = document.createElement("form");
    form.className = "live-form account-form";
    form.innerHTML = '<label>Tên đăng nhập <input id="acc-user" autocomplete="username" required minlength="3" maxlength="32" pattern="[a-zA-Z0-9][a-zA-Z0-9._\\-]{2,31}"></label>' +
      '<label>Mật khẩu <input id="acc-pass" type="password" autocomplete="current-password" required minlength="8" maxlength="128"></label>' +
      '<button class="primary wide" type="submit" id="acc-in">Đăng nhập</button><button class="wide" type="button" id="acc-new">Tạo tài khoản mới</button>' +
      '<p class="small" id="acc-msg" role="status"></p><p class="small muted">Tài khoản lưu trên máy chủ của đề tài, mật khẩu chỉ lưu dạng băm. Chưa liên kết VNeID: tích hợp VNeID cần Bộ Công an cấp phép.</p>';
    el.after(form);
    if (me.mode === "ACCOUNT") form.hidden = true;
    const msg = form.querySelector("#acc-msg");
    const why = code => ({LOGIN_FAILED: "Sai tên đăng nhập hoặc mật khẩu.", ACCOUNT_TEMPORARILY_LOCKED: "Sai quá 5 lần. Thử lại sau 5 phút.", USERNAME_TAKEN: "Tên này đã có người dùng.",
      USERNAME_3_TO_32_LOWERCASE: "Tên 3–32 ký tự: chữ, số, dấu chấm, gạch.", PASSWORD_LENGTH_8_TO_128: "Mật khẩu từ 8 ký tự.", PASSWORD_TOO_WEAK: "Mật khẩu quá dễ đoán.",
      REGISTRATION_CLOSED: "Máy chủ đang tắt đăng ký mới."}[code] || code);
    const act = async fn => {
      msg.textContent = "Đang gửi…";
      try { await fn(form.querySelector("#acc-user").value, form.querySelector("#acc-pass").value); msg.textContent = ""; form.hidden = true; form.querySelector("#acc-pass").value = ""; await afterSignIn(el); }
      catch (e) { msg.textContent = why(e.code); }
    };
    form.onsubmit = e => { e.preventDefault(); act(API.signIn); };
    form.querySelector("#acc-new").onclick = () => { if (form.reportValidity()) act(API.register); };
    const guest = [...document.querySelectorAll("#c1 .screen-body > button")].find(b => !b.classList.contains("demo"));
    if (guest) {
      guest.textContent = me.mode === "ACCOUNT" ? "Đăng xuất" : "Dùng chế độ khách";
      guest.onclick = async () => {
        try { await API.logout(); } catch { /* already guest */ }
        await sessionView(el); form.hidden = false; guest.textContent = "Dùng chế độ khách"; refreshPrivacy(); refreshReports();
        if (APP_MODE) location.hash = "#c2";
      };
    }
    document.querySelector('label[for="c1-loc"] b').textContent = "Nhu cầu tiếp cận";
    document.querySelector('label[for="c1-loc"]').nextElementSibling.textContent = "Scope accessibility: chỉ gửi nhãn tối giản. Không thu GPS thật.";
    document.getElementById("c1-loc").checked = false;
  }

  async function homeTrip() {
    const body = document.querySelector("#c2 .screen-body");
    if (!body) return;
    let box = document.getElementById("c2-trip");
    if (!box) {
      box = document.createElement("section");
      box.id = "c2-trip"; box.className = "card raised";
      body.querySelector(".home-head")?.after(box);
    }
    const t = trip.get();
    if (!t) {
      box.innerHTML = '<div class="card-head"><b>Chuyến quen của bạn</b></div><p class="small">Chưa lưu chuyến nào. Chọn điểm đi, điểm đến ở <a href="#c3">Tìm tuyến</a> rồi bấm "Lưu làm chuyến quen".</p>';
      return;
    }
    box.innerHTML = '<div class="card-head"><b>Nhà → Cơ quan</b>' + tag("LIVE SIMULATION", "SUMO · Văn Thánh") + '</div><p class="small muted">Đang tính tuyến…</p>';
    await places();
    if (localStorage.getItem(ADVICE_KEY) === "1" && SIGNED.has(ctx.me?.mode)) await API.consent(["schedule"], 3600).catch(() => {});
    try {
      const {route, d} = await routeAndDeparture(t);
      const go = d?.recommended_departure_s ?? t.depart;
      box.innerHTML = '<div class="card-head"><b>Nhà → Cơ quan</b>' + tag("LIVE SIMULATION", "SUMO · Văn Thánh") + "</div>" +
        '<p class="small">' + esc(placeName(t.o)) + " → " + esc(placeName(t.d)) + "</p>" +
        '<div class="trip-row"><div><small class="muted">Nên đi lúc</small><p class="mono huge">' + hhmm(go) + '</p></div><div class="right"><small class="muted">Dự kiến</small><p class="mono mid">' + travel(route) + "</p></div></div>" +
        '<p class="reason small">' + (d && d.opted_in !== false && d.reason !== "not_opted_in" ? (d.shift_s ? "Dời " + Math.round(d.shift_s / 60) + " phút so với giờ quen " + hhmm(t.depart) + "." : "Giữ giờ quen " + hhmm(t.depart) + ".") : "Chưa có đề xuất giờ đi cho tuyến này.") +
        " " + (route.distance_m / 1000).toLocaleString("vi-VN", {maximumFractionDigits: 1}) + " km · tính lúc " + new Date().toLocaleTimeString("vi-VN") + "</p>" +
        '<p class="small muted">Thời gian từ mô phỏng SUMO trên mạng OSM Văn Thánh, chưa hiệu chỉnh bằng số đếm thật.</p>';
    } catch (e) { box.innerHTML = '<div class="card-head"><b>Nhà → Cơ quan</b></div><p class="small">' + (e.code === "NO_ROUTE" ? NO_ROUTE + ' <a href="#c3">Sửa chuyến</a>' : err(e)) + "</p>"; }
  }

  async function c2() {
    homeTrip().catch(() => {});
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
    const pl = await places(), saved = trip.get();
    const list = pl.list;
    const sel = (id, v) => '<select id="' + id + '" required><option value="">— Chọn ' + (id === "r-o" ? "điểm đi" : "điểm đến") + " —</option>" + list.map(e => '<option value="' + esc(e.id) + '"' + (e.id === v ? " selected" : "") + ">" + esc(e.label) + "</option>").join("") + "</select>";
    el.innerHTML = '<div class="live-form"><label>Điểm đi ' + sel("r-o", saved?.o) + "</label><label>Điểm đến " + sel("r-d", saved?.d) +
      '</label><label>Phương tiện <select id="r-v">' + [["motorcycle", "Xe máy"], ["car", "Ô tô"], ["bus", "Xe buýt"]].map(([v, t]) => '<option value="' + v + '"' + (saved?.v === v ? " selected" : "") + ">" + t + "</option>").join("") + "</select></label></div>" +
      '<button class="primary wide" id="r-go" type="button">Tìm tuyến</button><label class="toggle small"><input id="r-advice" type="checkbox" checked> Dùng chuyến quen để gợi ý giờ đi (có thể thu hồi ở Quyền riêng tư)</label><button class="wide" id="r-save" type="button">Lưu làm chuyến quen (Nhà → Cơ quan)</button><p class="small muted" id="r-saved" role="status"></p><div id="r-out"></div>' +
      (pl.named ? "" : "<p class='small muted'>Mạng chưa có tên đường nên hiện mã đoạn đường SUMO.</p>");
    document.getElementById("r-save").onclick = async () => {
      if (!document.getElementById("r-o").value || !document.getElementById("r-d").value) { document.getElementById("r-saved").textContent = "Chọn điểm đi và điểm đến trước."; return; }
      const advice = document.getElementById("r-advice").checked;
      localStorage.setItem(ADVICE_KEY, advice ? "1" : "0");
      if (advice && SIGNED.has(ctx.me?.mode)) await API.consent(["schedule"], 3600).catch(() => {});
      const t = {o: document.getElementById("r-o").value, d: document.getElementById("r-d").value, v: document.getElementById("r-v").value, depart: 27600 + Number(document.getElementById("c3-shift").value) * 60};
      trip.set(t);
      document.getElementById("r-saved").textContent = "Đã lưu: " + placeName(t.o) + " → " + placeName(t.d) + ", đi lúc " + hhmm(t.depart) + ". Trang chủ sẽ hiện chuyến này.";
      c2().catch(() => {});
    };
    document.getElementById("r-go").onclick = async () => {
      const out = document.getElementById("r-out");
      if (!document.getElementById("r-o").value || !document.getElementById("r-d").value) { out.innerHTML = "<p class='small'>Chọn điểm đi và điểm đến.</p>"; return; }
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
          const o = (r.options || {})[p] || {};
          if (p === "reliable" && o.status !== "AVAILABLE") return '<p class="small"><b>' + names[p] + "</b> chưa có: cần số đếm xe thật để tính độ ổn định.</p>";
          // with no calibrated ETA the fastest option falls back to the shortest empty-road route
          const route = r.routes.find(x => x.route_id === (o.route_id || r.selected_route_id)) || (p === "fastest" ? r.routes[0] : null);
          return '<p class="small"><b>' + names[p] + "</b> " + (route ? travel(route) + " · " + (route.distance_m / 1000).toLocaleString("vi-VN", {maximumFractionDigits:1}) + " km · " + route.edges.length + " đoạn" + (route.estimate_source === "FREE_FLOW_PROXY" ? "" : " · " + esc(route.estimate_source)) : (r.status === "NO_ROUTE" || !r.routes?.length ? NO_ROUTE : tag(o.status === "BLOCKED" ? "BLOCKED" : "UNAVAILABLE", esc(o.reason || o.status || "NO_ROUTE")))) + "</p>";
        }).join("") + "<p class='small muted'>" + (fast.eta_interval_s == null ? "Thời gian là cận dưới khi đường thoáng; chưa có khoảng dao động vì chưa hiệu chỉnh bằng số đếm thật." : "Khoảng dao động: " + fast.eta_interval_s) + "</p>";
        const route = fast.routes?.find(x => x.route_id === fast.selected_route_id) || fast.routes?.[0];
        if (route) {
          try {
            const d = await API.departures({network_id:"van-thanh-v2", network_sha256:ctx.sha, original_route:route.edges.slice(0, 200), vehicle_type:q.vehicle_type,
              original_departure_s:depart, earliest_s:depart - 1800, latest_s:depart + 1800, as_of_s:depart - 1800, mode:"D3", opted_in:true});
            const shift = Math.round((d.shift_s || 0) / 60);
            const why = d.reason === "not_opted_in" || d.consent_applied === false ? " Bật “Dùng chuyến quen để gợi ý giờ đi” và đăng nhập để nhận gợi ý theo chuyến của bạn." : "";
            out.insertAdjacentHTML("beforeend", '<p class="small"><b>Giờ đi</b> ' + (shift ? "Nên đi lúc " + hhmm(d.recommended_departure_s) + " (" + (shift > 0 ? "muộn" : "sớm") + " hơn " + Math.abs(shift) + " phút so với " + hhmm(d.original_departure_s) + ")." : "Giữ giờ đi " + hhmm(d.original_departure_s) + ": chưa thấy giờ nào tốt hơn.") + why + "</p>");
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

  async function c5() {
    const el = card("c5", "Hành trình kết hợp", tag("UNAVAILABLE"));
    el.innerHTML = '<p class="small">Chưa có nguồn dữ liệu thật cho lịch metro số 1, chỗ trống bãi gửi xe và xe buýt. Màn hình này sẽ hiện chặng đi khi có nguồn (GTFS hoặc API của đơn vị vận hành).</p>';
  }

  async function c6() {
    const el = card("c6", "Sự kiện an toàn thật", tag("RECORDED REPLAY", "Mô phỏng"));
    const run = await latestRun("van-thanh-v2");
    const ev = await API.replayAll(run, "safety_event", 12, 50);
    try {
      const open = (await API.incidents()).incidents.filter(x => x.status !== "DISMISSED").slice(0, 6);
      const body = document.querySelector("#c6 .screen-body");
      let box = document.getElementById("c6-reports");
      if (!box && body) { box = document.createElement("section"); box.id = "c6-reports"; box.className = "card raised"; el.closest(".live-card").after(box); }
      if (box) box.innerHTML = '<div class="card-head"><b>Phản ánh của người dân</b>' + tag("OBSERVED", "Người dân gửi") + "</div>" + (open.length
        ? open.map(x => '<p class="small"><b>' + esc(CATEGORY[x.category] || x.category) + "</b> · " + esc(x.edge_id ? placeName(x.edge_id) : "không rõ vị trí") + " · " + new Date(x.created_utc_s * 1000).toLocaleTimeString("vi-VN") + " · " + esc(STATUS[x.status] || x.status) + "</p>").join("")
        : '<p class="small">Chưa có phản ánh nào đang mở.</p>');
    } catch { /* reports are optional here */ }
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
    if (SIGNED.has(s.mode)) {
      el.insertAdjacentHTML("beforeend", '<button class="wide" id="p-revoke" type="button">Thu hồi mọi đồng thuận</button>');
      document.getElementById("p-revoke").onclick = async () => { try { await API.revoke(); await refreshPrivacy(); } catch (e) { el.innerHTML = err(e); } };
    }
  }

  async function refreshReports() {
    const el = document.querySelector("#c10 .live-body");
    if (!el) return;
    const [s, r] = await Promise.all([API.session(), API.incidents()]);
    const mine = SIGNED.has(s.mode) ? r.incidents.filter(x => x.alias === s.alias) : [];
    el.innerHTML = !SIGNED.has(s.mode)
      ? '<p class="small">Cần đăng nhập để gửi. <a href="#c1">Đăng nhập</a>.</p>'
      : mine.length
        ? '<ol class="reports">' + mine.slice(0, 5).map(x => "<li><b>" + esc(CATEGORY[x.category] || x.category) + "</b> · " + esc(x.edge_id ? placeName(x.edge_id) : "không rõ vị trí") + " · <span class='state on'>" + esc(STATUS[x.status] || x.status) + "</span><small class='mono'>" + esc(x.incident_id) + " · " + new Date(x.created_utc_s * 1000).toLocaleTimeString("vi-VN") + "</small></li>").join("") + "</ol>"
        : '<p class="small">Bạn chưa gửi phản ánh nào.</p>';
  }

  async function c10() {
    card("c10", "Phản ánh của bạn", tag("OBSERVED", "Lưu trên hệ thống · chưa chuyển cơ quan"));
    const send = document.getElementById("c10-send"), why = document.getElementById("c10-why"), loc = document.getElementById("c10-loc");
    let network = null;
    for (const n of ["van-thanh-v2", "dpla-lab-v1"]) {
      try {
        let opts;
        if (n === "van-thanh-v2") {  // residents pick a street, not an edge id
          opts = (await places()).list.map(p => '<option value="' + esc(p.id) + '">' + esc(p.name || p.id) + "</option>");
        } else {
          const geo = await API.map(n);
          const ids = geo.features.map(f => f.properties?.edge_id || f.id).filter(id => !id.startsWith(":"));
          const step = Math.max(1, Math.floor(ids.length / 40));
          opts = [...new Set(ids)].filter((_, i) => i % step === 0).map(id => '<option value="' + esc(id) + '">' + esc(id) + "</option>");
        }
        loc.innerHTML = '<select id="c10-edge" aria-label="Đoạn đường"><option value="">Không rõ vị trí</option>' + opts.join("") + "</select>";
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
        send.disabled = true; setTimeout(() => { send.disabled = false; }, 5000);  // no accidental double reports
        refreshReports(); return;
      } catch (e) {
        why.textContent = e.code === "MOCK_SESSION_REQUIRED" ? "Cần đăng nhập: mở mục Tài khoản (Tôi → Đăng nhập)." : e.code === "PII_NOT_ALLOWED" ? "Mô tả có vẻ chứa số điện thoại, email hoặc số giấy tờ. Hãy xóa rồi gửi lại." : "Không gửi được: " + (e.code || e.message);
      }
      send.disabled = false;
      refreshReports();
    };
    await refreshReports();
  }

  /* C11: a resident rides their usual route at rush hour. Roads, names and turn rules are the real
     Van Thanh network; congestion is the portal's live jam map when it has jams here, else the most
     congested recorded SUMO minute (said on screen). The ride itself is a scenario. */
  const STATE_COLOR = {CONGESTED: "var(--color-traffic-congested-hex, #D64545)", SLOW: "var(--color-traffic-slow-hex, #E0A100)"};
  const km = m => (m / 1000).toLocaleString("vi-VN", {maximumFractionDigits: 1}) + " km";
  // streets of a stretch, longest first, main streets before alleys, leaving out the ones in `not`
  const streets = (rows, not = []) => {
    const skip = new Set(not.map(r => r.name)), len = new Map();
    for (const r of rows) if (r.name && !skip.has(r.name)) len.set(r.name, (len.get(r.name) || 0) + r.length_m);
    return [...len].sort((a, b) => (a[0].startsWith("Hẻm") - b[0].startsWith("Hẻm")) || b[1] - a[1]).map(x => x[0]);
  };

  // frame: [west, south, east, north] to show exactly that box (already padded by the caller)
  function simMap(svg, geo, states, routes, frame) {
    const lines = new Map();
    for (const f of geo.features) lines.set(f.properties.edge_id, f.geometry.coordinates);
    const pts = routes.flatMap(r => r.flatMap(e => lines.get(e) || []));
    if (!pts.length) return null;
    const lat0 = pts[0][1] * Math.PI / 180, kx = Math.cos(lat0);
    let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
    if (frame) {
      [x0, y0, x1, y1] = [frame[0] * kx, frame[1], frame[2] * kx, frame[3]];
    } else {
      for (const [lng, lat] of pts) { x0 = Math.min(x0, lng * kx); x1 = Math.max(x1, lng * kx); y0 = Math.min(y0, lat); y1 = Math.max(y1, lat); }
      const pad = Math.max(x1 - x0, y1 - y0) * 0.18 + 0.0006;
      x0 -= pad; x1 += pad; y0 -= pad; y1 += pad;
    }
    const W = 320, H = 240, s = Math.min(W / (x1 - x0), H / (y1 - y0));
    const ox = (W - (x1 - x0) * s) / 2, oy = (H - (y1 - y0) * s) / 2;
    const xy = ([lng, lat]) => [ox + (lng * kx - x0) * s, H - oy - (lat - y0) * s];
    const d = coords => "M" + coords.map(p => xy(p).map(v => v.toFixed(1)).join(" ")).join("L");
    let base = "", jam = "";
    for (const [id, c] of lines) {
      const inView = c.some(([lng, lat]) => lng * kx >= x0 && lng * kx <= x1 && lat >= y0 && lat <= y1);
      if (!inView) continue;
      base += d(c);
      if (states[id]) jam += '<path d="' + d(c) + '" stroke="' + STATE_COLOR[states[id]] + '" stroke-width="4" fill="none" stroke-linecap="round"/>';
    }
    // routes under the jam colours, so a jammed stretch of the route still shows red
    svg.innerHTML = '<path d="' + base + '" stroke="var(--line)" stroke-width="2" fill="none"/><g id="c11-routes"></g>' + jam +
      '<circle id="c11-dot" cx="-20" cy="-20" r="6" fill="var(--primaryBg)" stroke="var(--surface)" stroke-width="3"/>';
    return {lines, xy, d};
  }

  function drawRoutes(view, planned, alt, active) {
    const g = document.getElementById("c11-routes");
    const path = (edges, color, dash, width) => '<path d="' + edges.map(e => view.lines.get(e)).filter(Boolean).map(view.d).join("") +
      '" stroke="' + color + '" stroke-width="' + width + '" fill="none" stroke-linecap="round" stroke-linejoin="round"' + (dash ? ' stroke-dasharray="7 5"' : "") + "/>";
    g.innerHTML = (alt ? path(alt, "var(--color-traffic-free-hex, #1F9D55)", active !== "alt", active === "alt" ? 5 : 4) : "") +
      path(planned, "var(--color-brand-primary, #0A6CFF)", active === "alt", active === "alt" ? 3 : 5);
  }

  function pointAt(view, edge, frac) {
    const c = view.lines.get(edge);
    if (!c) return null;
    const seg = []; let total = 0;
    for (let i = 1; i < c.length; i++) { const p = view.xy(c[i - 1]), q = view.xy(c[i]); const l = Math.hypot(q[0] - p[0], q[1] - p[1]); seg.push([p, q, l]); total += l; }
    let left = frac * total;
    for (const [p, q, l] of seg) { if (left <= l || l === 0) { const t = l ? left / l : 0; return [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]; } left -= l; }
    return view.xy(c[c.length - 1]);
  }

  // plays one trip: the dot rides the usual route, stops before the jam, offers the detour
  function ride(r, view, observed) {
    clearInterval(ctx.c11timer);
    const out = document.getElementById("c11-out"), alertBox = document.getElementById("c11-alert");
    alertBox.hidden = true;
    const planned = r.planned, alt = r.alternative;
    const ids = rows => rows.map(x => x.edge_id);
    drawRoutes(view, ids(planned.edges), null, "planned");
    let rows = planned.edges, i = 0, t = 0, asked = false, switched = false;
    const dot = document.getElementById("c11-dot");
    const speedup = Math.max(1, planned.eta_s / (window.HCMC_RIDE_S || 40));  // the whole ride plays in about 40 s
    const jamAt = r.first_jam ? r.first_jam.index : alt ? alt.diverge_index : -1;
    const warnAt = jamAt < 0 ? -1 : Math.max(0, Math.min(alt ? alt.diverge_index : jamAt, jamAt) - 1);
    out.textContent = "Đang đi theo tuyến quen qua " + streets(planned.edges).slice(0, 3).join(", ") + ".";
    const left = () => rows.slice(i).reduce((a, x) => a + x.seconds, 0) - t;
    const step = () => {
      if (i >= rows.length) {
        clearInterval(ctx.c11timer);
        document.getElementById("c11-left").textContent = "0 phút";
        document.getElementById("c11-street").textContent = (rows[rows.length - 1].name || "Điểm đến") + " · đã đến";
        const took = (switched ? alt.eta_s : planned.eta_s);
        out.textContent = "Đã đến nơi sau khoảng " + min(took) + "." + (switched ? " Nếu giữ đường cũ: khoảng " + min(planned.eta_s) + "." : alt ? " Đường khác sẽ mất khoảng " + min(alt.eta_s) + "." : "");
        return;
      }
      const row = rows[i];
      const p = pointAt(view, row.edge_id, Math.min(1, row.seconds ? t / row.seconds : 1));
      if (p) { dot.setAttribute("cx", p[0].toFixed(1)); dot.setAttribute("cy", p[1].toFixed(1)); }
      if (warnAt >= 0 && i >= warnAt && !asked) {
        asked = true;
        const jam = r.first_jam;
        if (alt) {
          clearInterval(ctx.c11timer);
          drawRoutes(view, ids(planned.edges), ids(alt.edges), "planned");
          alertBox.hidden = false;
          alertBox.innerHTML = '<div class="card-head"><b>Phía trước đang kẹt</b>' + (observed ? tag("OBSERVED", "Thật") : tag("RECORDED REPLAY", "Mô phỏng")) + "</div>" +
            (jam ? '<p class="small"><b>' + esc(jam.name || "Đoạn phía trước") + "</b> chỉ còn khoảng " + esc(Number(jam.speed_kmh).toLocaleString("vi-VN", {maximumFractionDigits: 1})) + " km/h.</p>" : '<p class="small">Đoạn phía trước đông xe, đi chậm.</p>') +
            '<p class="small">Đi qua <b>' + esc(streets(alt.edges.slice(alt.diverge_index), planned.edges).slice(0, 3).join(", ") || "đường khác") + "</b>: " + (alt.extra_m >= 50 ? "dài hơn " + km(alt.extra_m) + " nhưng" : "dài gần bằng tuyến quen,") +
            " nhanh hơn khoảng " + min(alt.saving_s) + " (" + min(alt.eta_s) + " so với " + min(planned.eta_s) + ").</p>" +
            '<button class="primary wide" id="c11-yes" type="button">Đổi sang đường này</button><button class="wide" id="c11-no" type="button">Đi tiếp đường cũ</button>';
          const resume = useAlt => {
            alertBox.hidden = true;
            if (useAlt) { switched = true; rows = alt.edges; }
            drawRoutes(view, ids(planned.edges), ids(alt.edges), useAlt ? "alt" : "planned");
            out.textContent = useAlt ? "Đã đổi tuyến. Đi tiếp qua " + streets(alt.edges.slice(alt.diverge_index), planned.edges).slice(0, 3).join(", ") + "." : "Giữ đường cũ, sẽ đi qua đoạn kẹt.";
            ctx.c11timer = setInterval(step, 100);
          };
          document.getElementById("c11-yes").onclick = () => resume(true);
          document.getElementById("c11-no").onclick = () => resume(false);
          document.getElementById("c11-yes").focus();
          return;
        }
        if (jam) out.textContent = "Phía trước " + (jam.name || "có đoạn") + " đang kẹt, nhưng không có đường nào nhanh hơn.";
      }
      document.getElementById("c11-street").textContent = (row.name || "Đoạn không tên") + (row.state === "CONGESTED" ? " · kẹt" : row.state === "SLOW" ? " · chậm" : "");
      document.getElementById("c11-left").textContent = min(Math.max(0, left()));
      t += speedup * 0.1;
      while (i < rows.length && t >= rows[i].seconds && (asked || i !== warnAt)) { t -= rows[i].seconds; i++; }
    };
    ctx.c11timer = setInterval(step, 100);
  }

  const RIDE_UI = '<div class="map-well well"><svg id="c11-map" class="mini-map" viewBox="0 0 320 240" role="img" aria-label="Bản đồ tuyến đi. Cam là đoạn kẹt, vàng là đoạn chậm."></svg></div>' +
    '<p class="small muted">Xanh dương: tuyến quen · Xanh lá: đường khác · Cam: kẹt · Vàng: chậm</p>' +
    '<div id="c11-alert" class="card raised" role="alert" hidden></div>' +
    '<div class="trip-row"><div><small class="muted">Đang ở</small><p class="small" id="c11-street">—</p></div><div class="right"><small class="muted">Còn lại</small><p class="mono mid" id="c11-left">—</p></div></div>';
  const clock = s => new Date(s * 1000).toLocaleTimeString("vi-VN", {hour: "2-digit", minute: "2-digit"});

  async function vanThanh(el) {
    el.innerHTML = "<p class='small muted'>Đang đọc tình trạng kẹt xe khu Văn Thánh…</p>";
    const [snap, pl] = await Promise.all([API.tripSnapshot(), places()]);
    if (!el.isConnected) return;  // the resident switched views meanwhile
    const observed = snap.source === "OBSERVED_PUBLIC_PORTAL";
    const portalNote = observed ? "" : snap.portal_status === "NO_JAM_ON_NETWORK"
      ? "Bản đồ kẹt xe của Sở hiện không có vùng kẹt nào trên khu Văn Thánh, nên đang dùng mô phỏng. "
      : snap.portal_status ? "Chưa đọc được bản đồ kẹt xe của Sở (" + esc(snap.portal_status) + "), nên đang dùng mô phỏng. " : "";
    const srcLine = observed
      ? tag("OBSERVED", "Kẹt xe thật") + " " + esc(snap.attribution) + ", lúc " + clock(snap.fetched_utc_s)
      : tag("RECORDED REPLAY", "MÔ PHỎNG") + " Kẹt xe từ SUMO, lượt " + esc(snap.run_id) + " lúc " + hhmm(snap.as_of_s) + " (phút kẹt nhất, " + snap.congested_edges + " đoạn kẹt).";
    const pick = snap.suggested_trip || {};
    // the suggested trip may start or end on an edge the street list does not hold (an alley)
    const list = [...pl.list];
    for (const [id, name] of [[pick.o, pick.o_name], [pick.d, pick.d_name]]) {
      if (id && !list.some(p => p.id === id)) list.unshift({id, name: name || id, label: name || id});
    }
    const opts = sel => '<option value="">Chọn đường…</option>' + list.map(p => '<option value="' + esc(p.id) + '"' + (p.id === sel ? " selected" : "") + ">" + esc(p.label) + "</option>").join("");
    el.innerHTML = '<p class="small">' + srcLine + "</p><p class='small muted'>" + portalNote + esc(snap.note) + "</p>" + RIDE_UI +
      '<div class="live-form"><label>Điểm đi <select id="c11-o">' + opts(pick.o) + '</select></label><label>Điểm đến <select id="c11-d">' + opts(pick.d) + "</select></label></div>" +
      '<button class="primary wide" id="c11-go" type="button">Bắt đầu đi thử</button><p class="small" id="c11-out" role="status">' +
      (pick.o ? "Đã chọn sẵn một chuyến đi qua chỗ kẹt nhất. Có thể đổi điểm đi, điểm đến." : "Chọn điểm đi và điểm đến.") + "</p>";
    const svg = document.getElementById("c11-map");
    simMap(svg, ctx.geo, snap.edge_states, [[pick.o, pick.d, ...Object.keys(snap.edge_states)].filter(Boolean)]) ||
      simMap(svg, ctx.geo, snap.edge_states, [Object.keys(snap.edge_states).slice(0, 40)]);
    document.getElementById("c11-go").onclick = async () => {
      const o = document.getElementById("c11-o").value, d = document.getElementById("c11-d").value, out = document.getElementById("c11-out");
      if (!o || !d) { out.textContent = "Chọn điểm đi và điểm đến."; return; }
      clearInterval(ctx.c11timer); out.textContent = "Đang tính tuyến…";
      let r;
      try { r = await API.tripSim({o, d, v: "motorcycle", source: observed ? "portal" : "sumo"}); } catch (e) { out.innerHTML = err(e); return; }
      if (r.status !== "OK") { out.textContent = NO_ROUTE; return; }
      const view = simMap(svg, ctx.geo, r.snapshot.edge_states, [r.planned.edges.map(x => x.edge_id), r.alternative ? r.alternative.edges.map(x => x.edge_id) : []]);
      if (!view) { out.textContent = NO_ROUTE; return; }
      ride(r, view, observed);
    };
  }

  // a street box: type a name, pick one of the matches the backend finds in the city graph
  function streetBox(id, label, preset) {
    return '<label>' + label + ' <input id="' + id + '" list="' + id + '-list" autocomplete="off" placeholder="Gõ tên đường, ví dụ Điện Biên Phủ" value="' + esc(preset?.name || "") + '" data-edge="' + esc(preset?.id || "") + '"><datalist id="' + id + '-list"></datalist></label>';
  }
  function wireStreetBox(id) {
    const input = document.getElementById(id), list = document.getElementById(id + "-list");
    let found = [], wait = null;
    input.addEventListener("input", () => {
      const hit = found.find(p => p.name === input.value);
      input.dataset.edge = hit ? hit.id : "";
      clearTimeout(wait);
      if (hit || input.value.trim().length < 2) return;
      wait = setTimeout(async () => {
        try { found = (await API.cityPlaces(input.value.trim())).places; } catch { found = []; }
        list.innerHTML = found.map(p => '<option value="' + esc(p.name) + '"></option>').join("");
        const exact = found.find(p => p.name === input.value);
        if (exact) input.dataset.edge = exact.id;
      }, 250);
    });
  }

  async function city(el) {
    el.innerHTML = "<p class='small muted'>Đang đọc bản đồ kẹt xe của Sở cho toàn TP.HCM…</p>";
    const snap = await API.citySnapshot();
    if (!el.isConnected) return;
    const pick = snap.suggested_trip || {};
    const jammed = snap.portal_status === "JAM_IN_CITY";
    const status = jammed
      ? tag("OBSERVED", "Kẹt xe thật") + " " + esc(snap.attribution) + ", lúc " + clock(snap.fetched_utc_s) + ": " + snap.areas.length + " vùng kẹt trên đường lớn."
      : snap.portal_status === "NO_JAM_IN_CITY"
        ? tag("OBSERVED", "Kẹt xe thật") + " Lúc " + clock(snap.fetched_utc_s) + " bản đồ kẹt xe của Sở không có vùng kẹt nào trên đường lớn TP.HCM. Vẫn tìm tuyến được; muốn xem cảnh báo kẹt khi chưa có kẹt thật, chọn chế độ Văn Thánh (mô phỏng)."
        : tag("UNAVAILABLE") + " Chưa đọc được bản đồ kẹt xe của Sở (" + esc(snap.portal_status) + ").";
    const areas = (snap.areas || []).slice(0, 4).map(a => "<li>" + esc(a.description || "Vùng kẹt") + (a.speed_kmh != null ? " · khoảng " + a.speed_kmh.toLocaleString("vi-VN") + " km/h" : "") + (a.time ? " · " + esc(a.time) : "") + "</li>").join("");
    el.innerHTML = '<p class="small">' + status + "</p>" + (areas ? '<ul class="small">' + areas + "</ul>" : "") +
      "<p class='small muted'>" + esc(snap.note || "") + "</p>" + RIDE_UI +
      '<div class="live-form">' + streetBox("c11-o", "Điểm đi", pick.o ? {id: pick.o, name: pick.o_name} : null) + streetBox("c11-d", "Điểm đến", pick.d ? {id: pick.d, name: pick.d_name} : null) + "</div>" +
      '<button class="primary wide" id="c11-go" type="button">Bắt đầu đi thử</button><p class="small" id="c11-out" role="status">' +
      (pick.o ? "Đã chọn sẵn một chuyến đi vào chỗ đang kẹt thật. Có thể đổi điểm đi, điểm đến." : "Gõ tên đường cho điểm đi và điểm đến, rồi chọn trong danh sách.") + "</p>";
    wireStreetBox("c11-o"); wireStreetBox("c11-d");
    const svg = document.getElementById("c11-map");
    document.getElementById("c11-go").onclick = async () => {
      const o = document.getElementById("c11-o").dataset.edge, d = document.getElementById("c11-d").dataset.edge, out = document.getElementById("c11-out");
      if (!o || !d) { out.textContent = "Chọn điểm đi và điểm đến trong danh sách gợi ý tên đường."; return; }
      clearInterval(ctx.c11timer); out.textContent = "Đang tính tuyến trên toàn thành phố…";
      let r, geo;
      try {
        r = await API.cityTrip({o, d, v: "motorcycle"});
        if (r.status !== "OK") { out.textContent = "Không có đường lớn nối hai điểm này. Hãy chọn điểm khác."; return; }
        // widen the box to the map's 4:3 so the roads fill it (1° lng ≈ 0.985° lat here)
        let [w, s, e, n] = r.bbox, pad = Math.max(e - w, n - s) * 0.15 + 0.002;
        w -= pad; s -= pad; e += pad; n += pad;
        const kx = Math.cos((s + n) / 2 * Math.PI / 180), wide = (e - w) * kx, tall = n - s;
        if (wide < tall * 4 / 3) { const grow = (tall * 4 / 3 / kx - (e - w)) / 2; w -= grow; e += grow; }
        else { const grow = (wide * 3 / 4 - tall) / 2; s -= grow; n += grow; }
        geo = await API.cityMap(w, s, e, n);
        geo.frame = [w, s, e, n];
      } catch (e) { out.innerHTML = err(e); return; }
      // the route's own full lines: the box view is simplified and may leave small roads out
      const byId = new Map(geo.features.map(f => [f.properties.edge_id, f]));
      for (const [id, coords] of Object.entries(r.geometry || {})) {
        if (byId.has(id)) byId.get(id).geometry.coordinates = coords;
        else geo.features.push({properties: {edge_id: id}, geometry: {coordinates: coords}});
      }
      const view = simMap(svg, geo, geo.edge_states, [r.planned.edges.map(x => x.edge_id), r.alternative ? r.alternative.edges.map(x => x.edge_id) : []], geo.frame);
      if (!view) { out.textContent = "Không vẽ được bản đồ cho chuyến này."; return; }
      ride(r, view, true);
    };
  }

  async function c11() {
    const el = card("c11", "Đi thử khi kẹt xe", tag("LIVE SIMULATION", "Đường thật"));
    if (!el) return;
    el.innerHTML = '<div class="segmented" role="group" aria-label="Phạm vi"><button type="button" id="c11-city" aria-pressed="false">Toàn TP.HCM</button><button type="button" id="c11-vt" aria-pressed="false">Văn Thánh (mô phỏng)</button></div><div id="c11-body"></div>';
    const body = document.getElementById("c11-body");
    let shown = 0;
    const show = async mode => {
      const mine = ++shown;  // a slower earlier view must not paint over this one
      clearInterval(ctx.c11timer);
      document.getElementById("c11-city").setAttribute("aria-pressed", String(mode === "city"));
      document.getElementById("c11-vt").setAttribute("aria-pressed", String(mode !== "city"));
      const box = document.createElement("div");
      body.replaceChildren(box);
      try { await (mode === "city" ? city(box) : vanThanh(box)); } catch (e) {
        if (mine !== shown) return;
        box.innerHTML = e.code === "CITY_GRAPH_UNAVAILABLE"
          ? "<p class='small'>Máy chủ chưa có bản đồ đường lớn toàn TP.HCM. Người quản trị chạy <span class='mono'>python -m scripts.build_city_roads --fetch</span> một lần để tải từ OpenStreetMap.</p>"
          : err(e);
      }
    };
    let picked = false;  // once the resident picks a view, the automatic choice stays out
    document.getElementById("c11-city").onclick = () => { picked = true; show("city"); };
    document.getElementById("c11-vt").onclick = () => { picked = true; show("vt"); };
    // the city view first when the portal shows real jams; otherwise the Van Thanh simulation
    let first = "vt";
    try { if ((await API.citySnapshot()).portal_status === "JAM_IN_CITY") first = "city"; } catch { /* no city graph yet */ }
    if (!picked) await show(first);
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
    if (badge) { badge.hidden = false; badge.textContent = "Đã nối hệ thống · " + location.host; }
    addEventListener("hashchange", () => { if (location.hash === "#c10") refreshReports().catch(() => {}); });
    [["c1", c1], ["c2", c2], ["c3", c3], ["c4", c4], ["c5", c5], ["c6", c6], ["c7", c7], ["c8", refreshPrivacy], ["c10", c10], ["c11", c11]].forEach(([n, f]) => run(n, f));
  });
})();
