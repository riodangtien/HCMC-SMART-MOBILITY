"use strict";
const {tokens, icons, contrast, cvd, components} = window.designData;
const by = id => document.getElementById(id);
const root = document.documentElement;
const brandNames = {primary:"Xanh dương công nghệ", night:"Xanh đêm", white:"Trắng", ai:"Tím AI", warning:"Cam cảnh báo", slate:"Xanh xám", neutral:"Xám trung tính"};
const groupNames = {vehicle:"Phương tiện", infrastructure:"Hạ tầng", traffic:"Trạng thái", event:"Sự kiện", ai:"AI và dữ liệu", privacy:"Quyền riêng tư"};
const shapes = {hexagon:'<path d="M5 2h10l4 8-4 8H5l-4-8Z"/>', diamond:'<path d="M10 1l9 9-9 9-9-9Z"/>', circle:'<circle cx="10" cy="10" r="8"/>', square:'<rect x="2" y="2" width="16" height="16" rx="2"/>'};
const routePaths = {run:"/v1/runs", replay:"/v1/runs/{run_id}/replay", forecast:"/v1/forecast", map:"/v1/networks/{id}/map", events:"/v1/runs/{run_id}/events", dashboard:"/v1/dashboard/{screen}", dpla:"/v1/research/dpla", capabilities:"/v1/capabilities", twin:"/v1/twin/what-if", routing:"/v1/routing", models:"/v1/models", consent:"/v1/mock/consents", mock:"/v1/mock/session", network:"/v1/networks"};

function simulatedColor(key, value) {
  const mode = by("vision").value;
  return mode === "normal" ? value : cvd[key][mode];
}
function colorModel(hex) {
  const rgb = hex.slice(1).match(/../g).map(x => parseInt(x, 16));
  const k = 1 - Math.max(...rgb) / 255;
  const cmyk = rgb.map(x => k === 1 ? 0 : (1 - x / 255 - k) / (1 - k));
  return {rgb:rgb.join("/"), cmyk:[...cmyk, k].map(x => Math.round(x * 100)).join("/")};
}
function drawColor() {
  by("palette").innerHTML = Object.entries({...tokens.color.brand,...tokens.color.secondary}).map(([key, hex]) => {
    const sample = simulatedColor(key, hex);
    const model = colorModel(hex);
    return '<article class="swatch"><div class="paint" style="--sample:'+sample+'"></div><div><b>'+brandNames[key]+'</b><span class="mono">'+hex+'</span><small> · RGB '+model.rgb+' · CMYK '+model.cmyk+'</small></div></article>';
  }).join("");
  by("traffic").innerHTML = Object.entries(tokens.color.traffic).map(([key, state]) =>
    '<div class="traffic-row"><svg class="track" viewBox="0 0 58 20" aria-hidden="true"><path d="M4 10h'+(key === "stopped" ? '38' : '49')+'" stroke="'+simulatedColor(key,state.hex)+'" stroke-width="5" stroke-linecap="round" stroke-dasharray="'+state.dash+'"/>'+(key === "stopped" ? '<path d="m46 6 8 8m0-8-8 8" stroke="currentColor" stroke-width="2"/>' : '')+'</svg><span><b>'+state.label+'</b> <span class="meta">'+state.range+'</span></span></div>'
  ).join("") + '<div class="traffic-row"><span class="mono">—</span><span>Chưa rõ · thiếu nguồn V/C</span></div>';
  by("priority").innerHTML = Object.entries(tokens.priority).map(([key, state]) =>
    '<div class="priority-row"><span class="priority-mark">'+key.toUpperCase()+
    (state.shape === "none" ? "" : '<svg viewBox="0 0 20 20" aria-hidden="true" fill="'+simulatedColor(key,state.hex)+'">'+shapes[state.shape]+'</svg>')+
    '</span><span>'+state.label+'</span></div>'
  ).join("");
}
function drawContrast() {
  by("contrast").innerHTML = '<table><caption>Tỷ lệ theo các cặp sử dụng trong Preview</caption><thead><tr><th>Theme</th><th>Màu trước / nền</th><th>Tỷ lệ</th><th>Tối thiểu</th></tr></thead><tbody>'+
    contrast.map(row => '<tr><td>'+row.theme+'</td><td>'+row.fg+' / '+row.bg+'</td><td class="mono">'+row.ratio.toFixed(2)+':1</td><td>'+row.minimum+':1</td></tr>').join("")+'</tbody></table>';
}
function drawType() {
  const content = tokens.typography;
  const families = [["Ứng dụng","app","Cân nhắc trước khi đổi tuyến"],["Màn hình tường","wall","Điều hành giao thông"]];
  by("type-board").innerHTML = families.map(([title, scope, heading]) =>
    '<article class="panel"><h3>'+title+'</h3>'+
    [["Tiêu đề",heading,content.heading.large],["Tiêu đề phụ","Làn ưu tiên động",content.heading.medium],["Nội dung","Xe máy dừng đúng vạch trước khi xem gợi ý.",content.body],["Chú thích","Nguồn · Bản ghi mô phỏng",content.caption]].map(([kind, example, value]) => {
      const pt=value[scope+"Pt"];
      return '<div class="type-spec"><div style="font-size:'+(pt/12)+'rem;font-weight:'+value.weight+';line-height:1.18">'+example+'</div><small>'+kind+' · '+pt+' pt · '+value.weight+'</small></div>';
    }).join("")+'<div class="type-spec"><div class="mono" style="font-size:'+(content.data.value[scope+"MinPt"]/12)+'rem">00:00 · 123,45</div><small>DEMO kiểu số · '+content.data.value[scope+"MinPt"]+'–'+content.data.value[scope+"MaxPt"]+' pt · 500</small></div></article>'
  ).join("");
}
function iconImg(key, variant="outline", extra="") {
  return '<img '+extra+' class="icon-asset" src="icons/'+variant+'/'+key+'.svg" alt="" width="24" height="24">';
}
function drawIcons() {
  const variant=by("variant").value;
  by("icon-board").innerHTML=Object.entries(groupNames).map(([key,label]) =>
    '<div><h3>'+label+'</h3><div class="icon-row">'+icons.filter(icon=>icon.category===key).map(icon =>
      '<div class="icon-cell" data-kind="'+icon.status+'" title="'+icon.rationale+'">'+iconImg(icon.id,variant)+
      '<small>'+icon.label+'</small>'+(icon.status==="PROPOSED_EXTENSION"?'<em>Đề xuất</em>':'')+'</div>'
    ).join("")+'</div></div>').join("");
  by("construction").innerHTML='<div class="geometry">'+iconImg("motorbike",variant)+'<div><h3>Dựng hình xe máy</h3><p>Lưới 24 × 24, mép an toàn 2 px, nét bo đầu 2 px. Đường thân nghiêng để thể hiện chuyển động.</p></div></div>';
}
function componentMarkup(id, text, endpoint, variant) {
  const disabled = variant === "disabled" || variant === "loading";
  const attrs = disabled ? ' disabled aria-describedby="'+id+'-state"' : "";
  const button = (label, style="") => '<button type="button"'+attrs+(style?' class="'+style+'"':'')+'>'+label+'</button>';
  const card = (body, style="") => '<div class="specimen card '+style+'">'+body+'</div>';
  const labeled = (label, inner) => '<label>'+inner+' '+label+'</label>';
  const controls = {
    "primary-button": () => button(text,"primary"),
    "secondary-button": () => button(text),
    "icon-button": () => '<button type="button" aria-label="'+text+'"'+attrs+'>'+iconImg("replay")+'</button>',
    "toggle": () => labeled(text,'<input type="checkbox" role="switch"'+attrs+'>'),
    "checkbox": () => labeled(text,'<input type="checkbox"'+attrs+'>'),
    "radio": () => labeled(text,'<input type="radio" name="'+id+'"'+attrs+'>'),
    "dropdown": () => '<label class="field">'+text+'<select'+attrs+'><option>Văn Thánh V2</option><option>Fixture tổng hợp</option></select></label>',
    "slider": () => '<label class="field">'+text+' (DEMO)<input type="range" min="0" max="60" value="0"'+attrs+'></label>',
    "simulation-timeline": () => '<label class="field">'+text+' (DEMO)<input type="range" min="0" max="60" value="0"'+attrs+'></label>',
    "tab": () => '<div role="tablist" aria-label="Mẫu điều hướng"><button role="tab" aria-selected="true" aria-controls="sample-tabpanel" id="sample-tab"'+attrs+'>'+text+'</button></div><div id="sample-tabpanel" role="tabpanel" aria-labelledby="sample-tab">Nguồn · bản ghi mô phỏng</div>',
    "search": () => '<label class="field">'+text+'<input type="search" placeholder="VD mô phỏng: nút giao"'+attrs+'></label>',
    "kpi-card": () => card('<b>'+text+'</b><div class="mono kpi">— km/h</div><small>Chưa chọn bản ghi</small>'),
    "alert-card": () => card('<b>Cảnh báo giao thông</b><small>'+text+'</small>',"warning"),
    "ai-recommendation-card": () => card('<b>'+text+'</b><small>Lý do: thiếu dữ liệu quan sát.</small><small>Tin cậy: chưa có · Nguồn: DEMO giao diện.</small><button type="button" disabled>Áp dụng</button>',"ai"),
    "data-table": () => '<table><caption>'+text+'</caption><thead><tr><th>Thời điểm</th><th>Trạng thái</th></tr></thead><tbody><tr><td>—</td><td>Chưa có bản ghi</td></tr></tbody></table>',
    "tooltip": () => '<details><summary>'+text+'</summary><p>Phần dữ liệu đủ điều kiện để tạo dự báo.</p></details>',
    "legend": () => card('━ Thông thoáng<br>┄ Chậm<br>┅ Ùn tắc<br>··· × Tê liệt'),
    "traffic-flow-legend": () => card('━ Thông thoáng<br>┄ Chậm<br>┅ Ùn tắc<br>··· × Tê liệt'),
    "traffic-status-indicator": () => card(iconImg("traffic-slow")+' '+text+' · DEMO'),
    "traffic-signal-state": () => card(iconImg("signal")+' '+text+' · DEMO'),
    "priority-badge": () => card('<span class="priority-mark"><svg viewBox="0 0 20 20" aria-hidden="true" fill="var(--priority-p2-hex)">'+shapes.circle+'</svg></span>'+text+' · DEMO'),
    "vehicle-icon": () => card(iconImg("motorbike")+' '+text),
    "consent-toggle": () => labeled(text,'<input type="checkbox" role="switch"'+attrs+'>'),
    "data-delete-confirmation": () => card('<b>Xóa dữ liệu</b><small>'+text+'</small><button disabled type="button">Xác nhận</button>'),
    "metric-comparison": () => card('<b>'+text+'</b><small>Kịch bản A — · Kịch bản B —</small>'),
    "ai-explanation": () => '<details><summary>Lý do gợi ý</summary><p>'+text+'</p></details>',
    "route-card": () => card('<b>'+text+'</b><small>ETA — · Khoảng tin cậy chưa có</small>'),
    "lane-state-indicator": () => card('<b>Trạng thái làn: chưa rõ</b><small>'+text+'</small>')
  };
  const style = id.startsWith("ai-") ? "ai" : id === "error" ? "error" : "";
  const chip = '<span class="chip">'+text+'</span>';
  const inner = controls[id] ? controls[id]() : (style ? card(chip,style) : chip);
  const states = {loading:"Đang tải ví dụ", error:"Không đọc được dữ liệu mẫu", disabled:"Tương tác tạm khóa"};
  return '<article class="sample-panel" data-variant="'+variant+'"><h4>'+textTitle(id)+'</h4><div class="specimen"'+(variant === "loading" ? ' aria-busy="true"' : "")+'>'+inner+'</div>'+
    '<small id="'+id+'-state" class="sample-state '+variant+'">'+(states[variant] || routePaths[endpoint])+'</small></article>';
}
const componentList = Object.values(components).flat();
const textTitle = id => componentList.find(row => row[0] === id)[1];
function drawComponents() {
  const variant = by("state").value;
  const featured = ["kpi-card","ai-recommendation-card","alert-card"];
  by("featured").innerHTML = featured.map(id => {
    const [, , label, endpoint]=componentList.find(row=>row[0]===id);
    return componentMarkup(id,label,endpoint,variant);
  }).join("");
  const openGroups=[...by("library").querySelectorAll("details.component-group[open]")].map(x=>x.dataset.group);
  by("library").innerHTML=Object.entries(components).map(([label, list]) =>
    '<details class="component-group" data-group="'+label+'"'+(openGroups.includes(label)?" open":"")+'><summary>'+label+'</summary><div class="component-grid">'+
    list.filter(row=>!featured.includes(row[0])).map(([id,,value,endpoint])=>componentMarkup(id,value,endpoint,variant)).join("")+'</div></details>'
  ).join("");
}
by("vision").addEventListener("change",drawColor);
document.querySelectorAll(".segmented").forEach(group=>group.addEventListener("click",event=>{
  const pick=event.target.closest("button"); if(!pick) return;
  group.querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",String(b===pick)));
}));
by("variant").addEventListener("change",drawIcons);
by("state").addEventListener("change",drawComponents);
by("scale").addEventListener("click",()=>{
  const large=root.classList.toggle("large");
  by("scale").setAttribute("aria-pressed",String(large));
});
by("theme").addEventListener("click",()=>{
  const dark=root.dataset.theme!=="dark";
  root.dataset.theme=dark?"dark":"light";
  by("theme").setAttribute("aria-pressed",String(dark));
  by("theme").textContent=dark?"Nền sáng":"Nền tối";
});
document.querySelectorAll(".rail nav a").forEach(link=>link.addEventListener("click",()=>{
  document.querySelector(".rail nav [aria-current]")?.removeAttribute("aria-current");
  link.setAttribute("aria-current","location");
}));
function driveState() {
  const moving=by("moving").checked;
  if(moving) by("parked").checked=false;
  by("parked").disabled=moving;
  const allowed=!moving&&by("parked").checked;
  by("mobile-action").disabled=!allowed;
  by("drive-state").textContent=moving?"Đang di chuyển. Tương tác đã khóa.":(allowed?"Đã dừng. Có thể xem chi tiết.":"Chưa xác minh xe đã dừng. Tương tác đã khóa.");
}
by("moving").addEventListener("change",driveState);
by("parked").addEventListener("change",driveState);
by("mobile-action").addEventListener("click",()=>by("drive-state").textContent="Không có trạng thái làn đã xác minh trong ví dụ.");
by("reduce").addEventListener("change",()=>root.dataset.reduced=String(by("reduce").checked));
by("trigger-motion").addEventListener("click",()=>{
  const change=by("motion-demo").classList.toggle("changed");
  by("motion-demo").textContent=change?"Ùn tắc":"Chậm";
});
by("speak").addEventListener("click",()=>{
  const status=by("speech-status");
  if(!("speechSynthesis" in window)){status.textContent="Trình duyệt chưa hỗ trợ đọc thành tiếng.";return;}
  const voice=speechSynthesis.getVoices().find(v=>v.lang.toLowerCase().startsWith("vi") && v.localService);
  if(!voice){status.textContent="Chưa có giọng Việt cục bộ. Nội dung đã hiển thị bằng chữ.";return;}
  const speech=new SpeechSynthesisUtterance(by("speech-copy").textContent);
  speech.voice=voice; speech.lang=voice.lang;
  speech.onend=()=>status.textContent="Đã đọc xong.";
  speech.onerror=()=>status.textContent="Không phát được giọng đọc cục bộ.";
  speechSynthesis.cancel(); speechSynthesis.speak(speech);
});
drawColor();drawContrast();drawType();drawIcons();drawComponents();driveState();
