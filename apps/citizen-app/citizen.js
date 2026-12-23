"use strict";
/* Phase 05B Citizen App prototype. All values are DEMO; identity is mock; no real GPS, VNeID or personal data. */
const $ = id => document.getElementById(id);
const root = document.documentElement;
const APP = document.body.dataset.mode === "app";
const TAB_SCREEN = {home:"c2", route:"c3", alert:"c6", me:"c8"};
const ICONS = "../design-system/icons/outline/";
const icon = (name, label = "") => '<img class="icon" src="' + ICONS + name + '.svg" alt="' + label + '" width="24" height="24">';
const src = (s, text) => '<span class="src-tag" data-src="' + s + '">' + (text || s) + "</span>";
const sw = (id, label, note, checked = false, extra = "") =>
  '<div class="setting pressed"><div><label for="' + id + '"><b>' + label + "</b></label><small>" + note + '</small></div><input id="' + id + '" type="checkbox" role="switch"' + (checked ? " checked" : "") + extra + "></div>";
const tabbar = active => '<nav class="tabbar raised" aria-label="Điều hướng ứng dụng">' +
  [["home", "junction", "Trang chủ"], ["route", "detour", "Tuyến"], ["alert", "alert-history", "Cảnh báo"], ["me", "anonymity", "Tôi"]].map(([k, ic, t]) =>
    '<a href="#' + TAB_SCREEN[k] + '" class="tab' + (k === active ? " on" : "") + '"' + (k === active ? ' aria-current="page"' : "") + ">" + icon(ic) + "<span>" + t + "</span></a>").join("") + "</nav>";
const head = (title, back = true, tag = "") => '<header class="app-head">' + (back ? '<button class="round back" type="button" aria-label="Quay lại">‹</button>' : '<span class="round ghost" aria-hidden="true"></span>') +
  "<h2>" + title + '</h2><span class="head-tag">' + tag + "</span></header>";

const miniMap = () => '<svg class="mini-map" viewBox="0 0 320 150" role="img" aria-label="Bản đồ nhỏ giữa nhà và cơ quan, không gian giả lập">' +
  '<path d="M0 104C70 94 120 120 190 108S290 90 320 98" fill="none" stroke="var(--color-brand-primary)" stroke-opacity=".18" stroke-width="12"/>' +
  '<g stroke="var(--line)" stroke-width="7" stroke-linecap="round" fill="none"><path d="M20 30H300M20 125H300M60 10V140M170 10V140M260 10V140"/></g>' +
  '<path d="M60 125V78H170V30H260" fill="none" stroke="var(--color-traffic-free-hex)" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>' +
  '<path d="M170 78V30" stroke="var(--color-traffic-slow-hex)" stroke-width="5" stroke-dasharray="15 10" stroke-linecap="round"/>' +
  '<circle cx="60" cy="125" r="9" fill="var(--primaryBg)" stroke="var(--surface)" stroke-width="3"/><circle cx="260" cy="30" r="9" fill="var(--priority-p1-hex)" stroke="var(--surface)" stroke-width="3"/>' +
  '<text x="74" y="140" class="map-label">Nhà</text><text x="196" y="20" class="map-label">Cơ quan</text></svg>';

const SCREENS = [
  {id:"c1", title:"Đăng nhập và đồng thuận", task:"Vào ứng dụng bằng phiên mock, chọn từng quyền chia sẻ", render:() =>
    '<div class="screen-body"><div class="hero-badge raised">' + icon("mock-shield") + '</div><h2 class="big-title">Chào bạn</h2><p class="muted center demo">Phiên minh họa cho nghiên cứu. Ứng dụng không dùng VNeID, CCCD hay OTP thật.</p>' +
    '<div class="mock-id pressed demo">' + icon("mock-shield") + '<div><b>Xác minh mock</b><small>Danh tính giả lập · hết hạn khi đóng phiên</small></div>' + src("DEMO") + "</div>" +
    '<h3 class="group-title">Bạn muốn chia sẻ gì?</h3>' +
    sw("c1-loc", "Vị trí ẩn danh", "Chỉ dùng để tính tình trạng đường, không gắn với tên bạn.", true) +
    sw("c1-trip", "Lịch trình quen", "Gợi ý giờ đi cho tuyến nhà ↔ cơ quan. Lưu trên máy.") +
    sw("c1-attr", "Thuộc tính ưu tiên", "Ví dụ người khuyết tật, xe buýt. Chỉ gửi nhãn tối giản.") +
    '<p class="note">' + icon("revoke-consent") + " Có thể thu hồi bất cứ lúc nào trong mục Quyền riêng tư.</p>" +
    '<button class="primary wide demo" type="button">Tiếp tục với phiên mock</button><button class="wide" type="button">Dùng chế độ khách</button></div>'},

  {id:"c2", title:"Trang chủ", task:"Nhìn nhanh hành trình quen và giờ nên đi", render:() =>
    '<div class="screen-body">' + '<header class="home-head"><div><p class="muted small">' + new Date().toLocaleDateString("vi-VN", {weekday: "long", day: "numeric", month: "numeric"}) + '</p><h2 class="big-title left">' + (new Date().getHours() < 11 ? "Chào buổi sáng" : new Date().getHours() < 18 ? "Chào buổi chiều" : "Chào buổi tối") + '</h2></div><span class="avatar raised">' + icon("guest") + "</span></header>" +
    '<section class="card raised demo"><div class="card-head"><b>Nhà → Cơ quan</b>' + src("DEMO") + '</div><div class="map-well well">' + miniMap() + '</div><div class="trip-row"><div><small class="muted">Nên đi lúc</small><p class="mono huge">07:40</p></div><div class="right"><small class="muted">Dự kiến</small><p class="mono mid">32 phút</p></div></div><p class="reason">' + icon("forecast") + " Đoạn Điện Biên Phủ thường chậm sau 07:55 (dự báo H15, mạng mô phỏng).</p></section>" +
    '<div class="shortcuts">' + [["detour", "Tìm tuyến", "c3"], ["priority-lane", "Làn ưu tiên", "c4"], ["incident-report", "Phản ánh", "c10"]].map(([i, t, to]) => '<a class="shortcut raised" href="#' + to + '">' + '<span class="sc-icon pressed">' + icon(i) + "</span>" + t + "</a>").join("") + "</div>" +
    '<a class="data-row raised" href="#c11"><span class="sc-icon pressed">' + icon("traffic-congested") + '</span><div><b>Đi thử giờ kẹt xe</b><small>Xem app báo kẹt phía trước và gợi ý đường khác</small></div><span aria-hidden="true">›</span></a>' +
    '<p class="updated muted small demo">' + icon("clock") + " Cập nhật 07:12 · bản ghi mô phỏng</p></div>" + tabbar("home")},

  {id:"c3", title:"Tuyến và giờ đi", task:"So sánh ba loại tuyến và dời giờ đi ±30 phút", render:() =>
    head("Tuyến và giờ đi") + '<div class="screen-body">' +
    '<div class="route-card raised selected demo"><div class="card-head"><b>' + icon("motorbike") + ' Nhanh nhất</b><span class="pill-on">Đã chọn</span></div><p class="mono huge">32 <small>phút</small></p><p class="muted small">Khoảng dao động: <b>chưa có</b> · Quãng đường 9,4 km (proxy)</p></div>' +
    '<div class="route-card pressed off"><div class="card-head"><b>' + icon("confidence") + " Ổn định nhất</b>" + src("UNAVAILABLE") + '</div><p class="muted small">Cần dữ liệu khoảng tin cậy ETA. Chưa có trong Phase 04.</p></div>' +
    '<div class="route-card pressed off"><div class="card-head"><b>' + icon("bicycle") + " Xanh nhất</b>" + src("UNAVAILABLE", "CO₂ UNAVAILABLE") + '</div><p class="muted small">Chưa có mô hình phát thải. Không hiển thị số ước đoán.</p></div>' +
    '<section class="card raised"><label class="slider-label" for="c3-shift">Dời giờ đi <span class="mono" id="c3-out">07:40</span></label><input id="c3-shift" type="range" min="-30" max="30" step="5" value="0" aria-valuetext="07:40"><div class="scale mono small"><span>−30′</span><span>0</span><span>+30′</span></div><p class="reason demo">' + icon("forecast") + ' <span id="c3-reason">Đi 07:40: ít ùn tắc nhất trong khung đang xem.</span></p></section>' +
    '<button class="primary wide" type="button">Bắt đầu đi</button></div>'},

  {id:"c4", title:"Làn ưu tiên", task:"Đọc trạng thái làn nhanh, an toàn khi đang lái", dark:true, render:() =>
    head("Làn ưu tiên", true, src("DEMO", "DEMO · mô phỏng")) + '<div class="screen-body">' +
    '<div class="lane-hero demo"><div class="lane-strip" aria-hidden="true"><span></span><span class="prio"></span><span></span></div><div class="lane-text"><p class="xl">Làn trái</p><p class="lg">dành cho xe ưu tiên</p></div></div>' +
    '<div class="count raised demo"><span class="mono giant">42</span><span>giây đến khi trả làn</span></div>' +
    '<p class="warn pressed">' + icon("priority-lane") + " Giữ làn hiện tại. Không chuyển vào làn tím khi có xe buýt phía sau.</p>" +
    '<div class="lockable"><label class="toggle"><input id="c4-parked" type="checkbox" role="switch"> Xác nhận đang dừng</label><p class="small" id="c4-state" role="status"></p><button class="primary wide" id="c4-detail" type="button" disabled>Xem chi tiết làn</button></div>' +
    '<p class="small muted">Văn Thánh: DPLA thật đang BLOCKED. Màn hình đọc sự kiện mô phỏng.</p></div>'},

  {id:"c5", title:"Đa phương thức", task:"Theo dõi các chặng xe máy, gửi xe, metro, đi bộ", render:() =>
    head("Hành trình kết hợp", true, src("DEMO")) + '<div class="screen-body"><div class="total raised demo"><div><small class="muted">Tổng thời gian</small><p class="mono huge">41 <small>phút</small></p></div><div class="legs-mini">' + ["motorbike", "park-ride", "metro", "pedestrian-crossing"].map(i => '<span class="pressed">' + icon(i) + "</span>").join("") + "</div></div>" +
    '<ol class="legs demo">' + [
      ["motorbike", "Xe máy đến bãi gửi", "12 phút · 3,1 km", ""],
      ["park-ride", "Gửi xe P+R Rạch Chiếc", "Chỗ trống: " + src("UNAVAILABLE"), "Đi thẳng vào cổng B, cách ga 200 m"],
      ["metro", "Metro số 1 → Ba Son", "18 phút · lịch " + src("UNAVAILABLE"), "Lên toa giữa để ra gần cửa số 2"],
      ["pedestrian-crossing", "Đi bộ đến cơ quan", "6 phút · 450 m", ""]
    ].map(([i, t, m, tip], k) => '<li class="leg"><span class="leg-dot raised">' + icon(i) + '</span><div class="leg-card ' + (k === 1 ? "raised current" : "pressed") + '"><b>' + t + "</b><small>" + m + "</small>" + (tip ? '<p class="tip">' + tip + "</p>" : "") + "</div></li>").join("") + "</ol>" +
    '<p class="small muted">Chuỗi chặng là minh họa. Giờ thực của metro và bãi gửi chưa có nguồn.</p></div>'},

  {id:"c6", title:"Cảnh báo", task:"Biết loại sự kiện, thời lượng và cách tránh", render:() =>
    head("Cảnh báo quanh tuyến", false, src("DEMO", "Sự kiện tổng hợp")) + '<div class="screen-body">' +
    '<div class="segmented" role="group" aria-label="Lọc cảnh báo"><button type="button" aria-pressed="true">Tất cả</button><button type="button" aria-pressed="false">Ùn tắc</button><button type="button" aria-pressed="false">Ngập</button><button type="button" aria-pressed="false">Sự cố</button></div>' +
    [["traffic-congested", "Ùn tắc", "congested", "Điện Biên Phủ · cầu Sài Gòn", "Khoảng 25 phút", "Đi vòng Nguyễn Hữu Cảnh, thêm 4 phút"],
     ["flood", "Ngập", "p2", "Nguyễn Hữu Cảnh đoạn hầm", "Thời lượng: " + src("UNAVAILABLE"), null],
     ["collision", "Sự cố", "p1", "Va chạm làn phải, Xô Viết Nghệ Tĩnh", "Khoảng 15 phút", "Giữ làn trái"]
    ].map(([i, t, c, where, dur, det]) => '<article class="alert-card raised demo" data-kind="' + c + '"><div class="card-head"><span class="sc-icon pressed">' + icon(i) + "</span><div><b>" + t + "</b><small>" + where + '</small></div></div><p class="small">' + dur + "</p>" +
      (det ? '<p class="reason">' + icon("detour") + " " + det + "</p>" : '<p class="reason off">' + icon("state-unknown") + " Chưa có gợi ý đường vòng</p>") + "</article>").join("") +
    '<p class="small muted">Cảnh báo hết hạn sẽ tự hạ xuống mục Lịch sử.</p></div>' + tabbar("alert")},

  {id:"c7", title:"CMS hành trình", task:"Hiểu điểm ưu tiên của chuyến hiện tại và phản hồi", render:() =>
    head("Điểm chuyến đi", true, src("DEMO", "Nghiên cứu tổng hợp")) + '<div class="screen-body"><div class="score raised demo"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="50" class="ring-track"/><circle cx="60" cy="60" r="50" class="ring-val" style="--p:.62"/></svg><div><span class="mono giant">62</span><small>điểm chuyến · P2 Vừa</small></div></div>' +
    '<section class="card raised demo"><b>Năm cấu phần</b>' + [["Mục đích chuyến", 70], ["Thời gian nhạy cảm", 55], ["Phương tiện", 60], ["Hỗ trợ tiếp cận", 40], ["Điều kiện mạng", 80]].map(([t, v]) => '<div class="comp"><span>' + t + '</span><div class="bar-track pressed"><div class="bar" style="--w:' + v + '%"></div></div><span class="mono">' + v + "</span></div>").join("") + "</section>" +
    '<section class="card pressed demo"><b>Vì sao P2?</b><p class="small">Chuyến đi làm đúng giờ, có thể dời 10 phút. Không có thuộc tính ưu tiên đặc biệt.</p><p class="small">Thời gian tiết kiệm: ' + src("UNAVAILABLE") + "</p></section>" +
    '<p class="small muted">Điểm chỉ dùng cho chuyến này, hết hạn khi chuyến kết thúc. Không tạo hồ sơ xếp hạng cá nhân.</p><button class="wide" type="button">Phản hồi về điểm của chuyến</button></div>'},

  {id:"c8", title:"Quyền riêng tư", task:"Xem dữ liệu, mục đích, thu hồi và xóa", render:() =>
    head("Quyền riêng tư") + '<div class="screen-body">' +
    [["anonymity", "Vị trí ẩn danh", "Mục đích: tình trạng đường · Phạm vi: mạng mô phỏng", true], ["clock", "Lịch trình quen", "Mục đích: gợi ý giờ đi · Lưu trên máy", false], ["consent", "Thuộc tính ưu tiên", "Mục đích: tính điểm chuyến · Theo từng chuyến", false]].map(([i, t, m, on]) =>
      '<div class="data-row raised demo"><span class="sc-icon pressed">' + icon(i) + "</span><div><b>" + t + "</b><small>" + m + '</small></div><span class="state ' + (on ? "on" : "") + '">' + (on ? "Đang chia sẻ" : "Đã tắt") + "</span>" + (on ? '<button class="small-btn" type="button">Thu hồi</button>' : "") + "</div>").join("") +
    '<section class="card pressed"><div class="card-head"><b>' + icon("access-log") + " Nhật ký truy cập</b>" + src("BLOCKED") + '</div><p class="small">Nhật ký chi tiết chưa có backend. Khi có, mỗi dòng ghi ai đọc, lúc nào, vì sao.</p></section>' +
    '<section class="card raised danger"><div class="card-head"><b>' + icon("delete-data") + ' Xóa dữ liệu</b></div><p class="small">Xóa lịch trình quen trên máy này (mock). Xóa toàn bộ dữ liệu hiện ' + src("BLOCKED") + '.</p><button class="wide danger-btn" type="button" id="c8-del">Xóa lịch trình quen</button><p class="small" id="c8-out" role="status"></p></section>' +
    '<nav class="more" aria-label="Mục khác">' + [["pedestrian-crossing", "Chế độ tiếp cận", "c9"], ["priority-lane", "Điểm chuyến đi (CMS)", "c7"], ["metro", "Hành trình kết hợp", "c5"], ["incident-report", "Phản ánh sự cố", "c10"], ["traffic-congested", "Đi thử giờ kẹt xe", "c11"], ["mock-shield", "Phiên và đồng thuận", "c1"]].map(([i, t, to]) =>
      '<a class="data-row raised" href="#' + to + '"><span class="sc-icon pressed">' + icon(i) + "</span><div><b>" + t + '</b></div><span aria-hidden="true">›</span></a>').join("") + "</nav></div>" + tabbar("me")},

  {id:"c9", title:"Chế độ tiếp cận", task:"Chữ lớn, đọc thành tiếng, tương phản và hỗ trợ", render:() =>
    head("Chế độ tiếp cận") + '<div class="screen-body">' +
    '<div class="preview-text raised"><p class="mono small muted">Xem trước</p><p class="read" id="c9-text">Làn ưu tiên bên trái, còn 42 giây.</p><button type="button" id="c9-try">Đọc thử</button><p class="small" id="c9-status" role="status"></p></div>' +
    sw("c9-large", "Chữ lớn 150%", "Áp dụng cho toàn ứng dụng, nút tự xuống dòng.") +
    sw("c9-speak", "Đọc thành tiếng", "Dùng giọng tiếng Việt có sẵn trên máy. Chữ vẫn hiển thị.") +
    sw("c9-contrast", "Tương phản cao", "Viền rõ, bỏ bóng mờ.") +
    sw("c9-motion", "Giảm chuyển động", "Tắt hiệu ứng chuyển cảnh và nhấp nháy.") +
    '<section class="card raised demo"><div class="card-head"><b>' + icon("ambulance") + " Yêu cầu hỗ trợ đi khám</b>" + src("DEMO", "Mock") + '</div><p class="small">Gửi nhãn "cần hỗ trợ di chuyển" cho chuyến này. Không gửi hồ sơ bệnh án.</p><button class="wide" type="button">Tạo yêu cầu mẫu</button></section></div>' + tabbar("me")},

  {id:"c10", title:"Phản ánh", task:"Gửi phản ánh có ảnh, loại sự cố và vị trí", render:() =>
    head("Phản ánh sự cố", true, src("DEMO", "Mock")) + '<div class="screen-body">' +
    '<div class="photo well demo"><span class="sc-icon raised">' + icon("incident-report") + '</span><b>Thêm ảnh</b><small>Ảnh tổng hợp trong prototype. Mặt người và biển số sẽ được làm mờ trước khi gửi.</small></div>' +
    '<h3 class="group-title">Loại sự cố</h3><div class="types" role="radiogroup" aria-label="Loại sự cố">' + [["collision", "Va chạm", "minor_crash"], ["flood", "Ngập", "flooding"], ["traffic-congested", "Ùn tắc", "congestion"], ["road-closed", "Chắn đường", "obstruction"], ["signal", "Đèn hỏng", "signal_fault"], ["construction", "Khác", "other"]].map(([i, t, cat], k) =>
      '<button type="button" role="radio" data-cat="' + cat + '" aria-checked="' + (k === 1) + '" class="type' + (k === 1 ? " on" : "") + '">' + icon(i) + "<span>" + t + "</span></button>").join("") + "</div>" +
    '<div class="loc pressed">' + icon("junction") + '<div><b>Vị trí</b><small id="c10-loc">Nút H · không gian giả lập</small></div>' + src("DEMO") + "</div>" +
    '<label class="note-label" for="c10-note"><b>Mô tả ngắn</b><small>Không ghi số điện thoại, email, số giấy tờ.</small></label><textarea id="c10-note" maxlength="280" rows="3"></textarea>' +
    '<button class="primary wide" id="c10-send" type="button" disabled aria-describedby="c10-why">Gửi phản ánh</button><p class="small muted" id="c10-why" role="status">Mở ứng dụng qua backend (/ui/citizen-app/) để gửi phản ánh mock thật. Phản ánh không được chuyển cho cơ quan nào.</p></div>'},

  {id:"c11", title:"Đi thử giờ kẹt xe", task:"Đi theo tuyến quen, thấy đoạn phía trước kẹt, chọn đường khác dài hơn nhưng nhanh hơn", render:() =>
    head("Đi thử giờ kẹt xe", true) + '<div class="screen-body">' +
    '<section class="card raised demo"><div class="card-head"><b>' + icon("traffic-congested") + " Chuyến đi thử</b>" + src("DEMO") + '</div><div class="map-well well">' + miniMap() + '</div>' +
    '<p class="reason">' + icon("detour") + " Phía trước: Điện Biên Phủ đang kẹt. Đi Nguyễn Hữu Cảnh dài hơn 0,4 km nhưng nhanh hơn 3 phút.</p></section>" +
    '<p class="small muted demo">Mở ứng dụng qua backend (/ui/citizen-app/app.html#c11) để đi thử trên mạng đường Văn Thánh thật, với kẹt xe từ bản đồ kẹt xe của Sở Xây dựng hoặc lượt mô phỏng SUMO.</p></div>' + tabbar("route")}
];

function render() {
  $("jump").innerHTML = SCREENS.map(s => '<a class="jump-link" href="#' + s.id + '"><span class="mono">' + s.id.toUpperCase() + "</span>" + s.title + "</a>").join("");
  $("screens").innerHTML = SCREENS.map(s =>
    '<section class="device-wrap" id="' + s.id + '" aria-labelledby="' + s.id + '-t"><div class="device-cap"><span class="mono id">' + s.id.toUpperCase() + '</span><div><h2 id="' + s.id + '-t">' + s.title + '</h2><p class="muted small">' + s.task + "</p></div></div>" +
    '<div class="device raised"' + (s.dark ? ' data-theme="dark"' : "") + '><div class="status-bar mono" aria-hidden="true"><span>07:12</span><span class="notch"></span><span>5G ▮▮▮</span></div><div class="device-screen">' + s.render() + "</div></div></section>").join("");
  wire();
  if (APP) route();
}

/* App mode (app.html): one phone, hash routing between screens, tab bar and back buttons work. */
function route() {
  const id = SCREENS.some(x => "#" + x.id === location.hash) ? location.hash.slice(1) : "c1";
  document.querySelectorAll(".device-wrap").forEach(w => { const on = w.id === id; w.classList.toggle("active", on); w.hidden = !on; });
  const wrap = $(id), heading = wrap.querySelector(".app-head h2, .big-title");
  wrap.querySelector(".device-screen").scrollTop = 0;
  document.title = SCREENS.find(x => x.id === id).title + " · HCMC Smart Mobility";
  if (heading) { heading.setAttribute("tabindex", "-1"); if (route.started) heading.focus(); }
  route.started = true;
}

function c4State() {
  const moving = $("moving").checked, parked = $("c4-parked");
  if (moving) parked.checked = false;
  parked.disabled = moving;
  const ok = !moving && parked.checked;
  $("c4-detail").disabled = !ok;
  $("c4-state").textContent = moving ? "Đang di chuyển. Thao tác đã khóa." : ok ? "Đã dừng. Có thể xem chi tiết." : "Chưa xác minh đã dừng. Thao tác đã khóa.";
}

/* Real Web Speech API: reads only with a local Vietnamese voice; text stays on screen either way. */
function speak() {
  const status = $("c9-status");
  if (!("speechSynthesis" in window)) { status.textContent = "Trình duyệt chưa hỗ trợ đọc thành tiếng."; return; }
  const pick = () => speechSynthesis.getVoices().find(v => v.lang.toLowerCase().startsWith("vi"));
  const go = voice => {
    if (!voice) { status.textContent = "Máy chưa có giọng tiếng Việt. Cài giọng Việt trong cài đặt hệ điều hành để nghe."; return; }
    const u = new SpeechSynthesisUtterance($("c9-text").textContent);
    u.voice = voice; u.lang = voice.lang;
    u.onstart = () => { status.textContent = "Đang đọc bằng giọng " + voice.name + (voice.localService ? " (cục bộ)" : " (trực tuyến)") + "."; };
    u.onend = () => { status.textContent = "Đã đọc xong · " + voice.name + "."; };
    u.onerror = () => { status.textContent = "Không phát được giọng đọc."; };
    speechSynthesis.cancel(); speechSynthesis.speak(u);
  };
  const v = pick();
  if (v || speechSynthesis.getVoices().length) go(v);
  else speechSynthesis.addEventListener("voiceschanged", () => go(pick()), {once: true});
}

function wire() {
  const shift = $("c3-shift");
  shift.addEventListener("input", () => {
    const m = 7 * 60 + 40 + Number(shift.value);
    const t = String(Math.floor(m / 60)).padStart(2, "0") + ":" + String(m % 60).padStart(2, "0");
    $("c3-out").textContent = t; shift.setAttribute("aria-valuetext", t);
    $("c3-reason").textContent = Number(shift.value) > 10 ? "Đi " + t + ": vào khung ùn tắc, dự kiến thêm 9 phút (DEMO)." : Number(shift.value) < -10 ? "Đi " + t + ": đường thoáng nhưng đến sớm hơn giờ làm (DEMO)." : "Đi " + t + ": ít ùn tắc nhất trong khung đang xem.";
  });
  $("c4-parked").addEventListener("change", c4State);
  document.querySelectorAll(".back").forEach(b => b.addEventListener("click", () => { if (!APP) return; if (history.length > 1) history.back(); else location.hash = "#c2"; }));
  if (APP) document.querySelectorAll("#c1 .screen-body > button").forEach(b => b.addEventListener("click", () => { if (root.dataset.live !== "true") location.hash = "#c2"; }));
  $("c8-del").addEventListener("click", () => { $("c8-out").textContent = "Đã xóa lịch trình quen trên máy này (mock). Hiệu lực ngay cho phạm vi lịch trình."; });
  $("c9-large").addEventListener("change", e => { $("large").checked = e.target.checked; root.classList.toggle("large", e.target.checked); });
  $("c9-try").addEventListener("click", speak);
  $("c9-speak").addEventListener("change", e => { if (e.target.checked) speak(); });
  $("c9-motion").addEventListener("change", e => { root.dataset.reduced = String(e.target.checked); });
  $("c9-contrast").addEventListener("change", e => { root.dataset.contrast = e.target.checked ? "high" : ""; });
  document.querySelectorAll(".segmented").forEach(g => g.addEventListener("click", e => { const b = e.target.closest("button"); if (b) g.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", String(x === b))); }));
  document.querySelectorAll(".types").forEach(g => g.addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; g.querySelectorAll("button").forEach(x => { x.setAttribute("aria-checked", String(x === b)); x.classList.toggle("on", x === b); }); }));
  c4State();
}

$("moving").addEventListener("change", () => { root.dataset.moving = String($("moving").checked); c4State(); });
$("large").addEventListener("change", e => { root.classList.toggle("large", e.target.checked); const c = $("c9-large"); if (c) c.checked = e.target.checked; });
$("theme").addEventListener("click", () => {
  const dark = root.dataset.theme !== "dark";
  root.dataset.theme = dark ? "dark" : "light";
  $("theme").setAttribute("aria-pressed", String(dark)); $("theme").textContent = dark ? "Nền sáng" : "Nền tối";
});
if (APP) addEventListener("hashchange", route);
render();
