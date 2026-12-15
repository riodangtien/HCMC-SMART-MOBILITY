"use strict";
/* Public traffic cameras near Van Thanh, display only. The backend fetches each snapshot from the
   portal of Sở Xây dựng TP.HCM at most once per refresh_s, keeps it in memory and never stores it.
   window.HCMCCameras.mount(el, {max}) fills el and refreshes while el stays in the page. */
(() => {
  const esc = t => String(t ?? "—").replace(/[&<>"]/g, c => ({"&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;"}[c]));
  let listing = null, listedAt = 0;

  async function list() {
    if (listing && Date.now() - listedAt < 60000) return listing;
    const res = await fetch("/v1/cameras", {credentials: "same-origin"});
    if (!res.ok) throw Object.assign(new Error("CAMERA_LIST_FAILED"), {code: "HTTP_" + res.status});
    listing = await res.json(); listedAt = Date.now();
    return listing;
  }

  async function mount(el, opts = {}) {
    if (!el) return;
    let r;
    try { r = await list(); } catch (e) { el.innerHTML = '<p class="small muted">Camera UNAVAILABLE · ' + esc(e.code || e.message) + "</p>"; return; }
    if (r.status !== "AVAILABLE") {
      el.innerHTML = '<p class="small muted">Camera công khai UNAVAILABLE · <span class="mono">' + esc(r.reason) + '</span></p><p class="small muted">Xem trực tiếp trên <a href="https://giaothong.hochiminhcity.gov.vn/" target="_blank" rel="noopener">trang của Sở Xây dựng TP.HCM</a>.</p>';
      return;
    }
    const cams = r.cameras.slice(0, opts.max || 8);
    el.innerHTML = '<div class="cam-grid">' + cams.map(c =>
      '<figure class="cam pressed"><img alt="Ảnh camera ' + esc(c.name) + '" data-cam="' + esc(c.camera_id) + '" width="300" height="200" loading="lazy">' +
      "<figcaption><b>" + esc(c.name) + "</b><small>" + (c.distance_m != null ? c.distance_m.toLocaleString("vi-VN") + " m từ Văn Thánh" : "theo tên đường khu Văn Thánh") + (c.district ? " · " + esc(c.district) : "") +
      ' · <span class="cam-time">đang tải</span></small></figcaption></figure>').join("") + "</div>" +
      '<p class="small muted">Ảnh công khai của ' + esc(r.source) + ", làm mới mỗi " + r.refresh_s + " s." + (cams.some(c => c.distance_m == null) ? " Trang nguồn không công bố tọa độ nên camera được chọn theo tên và quận, có rà soát tay." : "") + " Chỉ hiển thị: không lưu, không dùng để tính KPI hay huấn luyện. Ảnh có thể có người và biển số.</p>";
    const refresh = () => {
      if (!el.isConnected) { clearInterval(timer); return; }
      el.querySelectorAll("img[data-cam]").forEach(img => {
        const next = new Image();
        next.onload = () => { img.src = next.src; img.closest("figure").classList.remove("cam-off"); img.closest("figure").querySelector(".cam-time").textContent = new Date().toLocaleTimeString("vi-VN"); };
        next.onerror = () => {
          const fig = img.closest("figure");
          fig.classList.add("cam-off");
          fig.querySelector(".cam-time").textContent = "ảnh tạm không tải được";
        };
        next.src = "/v1/cameras/" + encodeURIComponent(img.dataset.cam) + "/snapshot?t=" + Date.now();
      });
    };
    const timer = setInterval(refresh, r.refresh_s * 1000);
    refresh();
  }

  window.HCMCCameras = {mount, list};
})();
