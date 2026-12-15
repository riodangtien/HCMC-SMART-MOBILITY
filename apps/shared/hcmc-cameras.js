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
      '<figure class="cam pressed"><img alt="Ảnh camera ' + esc(c.name) + '" data-cam="' + esc(c.camera_id) + '" data-portal="' + esc(c.portal_image_url || "") + '" width="300" height="200" loading="lazy" referrerpolicy="no-referrer">' +
      "<figcaption><b>" + esc(c.name) + "</b><small>" + (c.distance_m != null ? c.distance_m.toLocaleString("vi-VN") + " m từ Văn Thánh" : "theo tên đường khu Văn Thánh") + (c.district ? " · " + esc(c.district) : "") +
      ' · <span class="cam-time">đang tải</span></small></figcaption></figure>').join("") + "</div>" +
      (opts.compact ? '<details class="small muted"><summary>Nguồn ảnh và quyền riêng tư</summary><p>' : '<p class="small muted">') + 'Ảnh công khai của ' + esc(r.source) + " (qua backend, hoặc trình duyệt tải thẳng từ trang nguồn khi backend bị từ chối), làm mới mỗi " + r.refresh_s + " s." + (cams.some(c => c.distance_m == null) ? " Trang nguồn không công bố tọa độ nên camera được chọn theo tên và quận, có rà soát tay." : "") + " Chỉ hiển thị: không lưu, không dùng để tính KPI hay huấn luyện. Ảnh có thể có người và biển số.</p>" + (opts.compact ? "</details>" : "") +
      (opts.compact && r.cameras.length > cams.length ? '<a class="small" href="' + esc(opts.more || "#") + '">Xem thêm ' + (r.cameras.length - cams.length) + " camera</a>" : "");
    const load = (img, direct) => {
      const fig = img.closest("figure"), next = new Image();
      next.onload = () => { img.src = next.src; fig.classList.remove("cam-off"); fig.querySelector(".cam-time").textContent = new Date().toLocaleTimeString("vi-VN") + (direct ? " · tải thẳng" : ""); };
      next.onerror = () => {
        // backend proxy refused: let this browser load the portal image itself, as the portal page does
        if (!direct && img.dataset.portal) { img.dataset.via = "portal"; load(img, true); return; }
        fig.classList.add("cam-off");
        fig.querySelector(".cam-time").textContent = "camera tạm ngừng phát hoặc không tải được";
      };
      next.referrerPolicy = "no-referrer";
      next.src = direct ? img.dataset.portal + (img.dataset.portal.includes("?") ? "&" : "?") + "t=" + Date.now()
        : "/v1/cameras/" + encodeURIComponent(img.dataset.cam) + "/snapshot?t=" + Date.now();
    };
    const refresh = () => {
      if (!el.isConnected) { clearInterval(timer); return; }
      el.querySelectorAll("img[data-cam]").forEach(img => load(img, img.dataset.via === "portal"));
    };
    const timer = setInterval(refresh, r.refresh_s * 1000);
    refresh();
  }

  window.HCMCCameras = {mount, list};
})();
