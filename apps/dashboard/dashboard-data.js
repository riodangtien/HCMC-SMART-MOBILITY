"use strict";
/* Prototype data for Phase 05B. Every value here is DEMO: made for layout review only,
   never a Phase 04 measurement or a research result. Contract notes follow the screen catalog. */
window.dashData = (() => {
  // Synthetic road network in a 640 × 400 box (không gian giả lập, not real geography).
  const nodes = {
    a:[40,70], b:[180,60], c:[330,80], d:[480,60], e:[610,90],
    f:[60,200], g:[200,190], h:[340,210], i:[470,190], j:[600,220],
    k:[40,330], l:[190,340], m:[320,330], n:[460,350], o:[610,330]
  };
  const edges = [
    ["a","b",.55],["b","c",.82],["c","d",1.02],["d","e",.74],
    ["f","g",.66],["g","h",1.08],["h","i",1.26],["i","j",.91],
    ["k","l",.48],["l","m",.62],["m","n",.97],["n","o",.58],
    ["a","f",.44],["f","k",.52],["b","g",.78],["g","l",.69],
    ["c","h",.99],["h","m",.88],["d","i",1.14],["i","n",.81],["e","j",.6],["j","o",.5],
    ["g","c",.71],["h","n",.93]
  ];
  const hotspots = [[340,210,90,1.26],[470,190,70,1.14],[330,80,60,1.02],[460,350,55,.97]];
  return {
    network: {nodes, edges, hotspots, scope:"Văn Thánh V2 · mạng mô phỏng", checksum:"sha256:9f3c…demo"},
    clock: "08:15 · 15/12/2026", run: "run demo-s1 · seed 42",
    d1: {
      kpi: [
        {label:"Tốc độ trung bình", value:"24,6", unit:"km/h", delta:"-1,8", dir:"down", icon:"clock"},
        {label:"Chỉ số TTI", value:"1,42", unit:"", delta:"+0,06", dir:"up", icon:"forecast"},
        {label:"Điểm ùn tắc", value:"4", unit:"đoạn", delta:"+1", dir:"up", icon:"traffic-congested"},
        {label:"Sự cố đang xử lý", value:"2", unit:"sự kiện", delta:"0", dir:"flat", icon:"incident-report"}
      ],
      alerts: [
        {p:"p0", title:"Xe cấp cứu tiếp cận nút H", meta:"Ưu tiên tín hiệu · 2 phút trước", icon:"ambulance"},
        {p:"p1", title:"Ùn tắc kéo dài trục G–H–I", meta:"V/C 1,26 · 6 phút", icon:"traffic-stopped"},
        {p:"p2", title:"Va chạm nhẹ làn phải đoạn D–I", meta:"Đã điều phối · 11 phút", icon:"collision"},
        {p:"p3", title:"Thi công đoạn M–N", meta:"Đến 17:00 · lịch tổng hợp", icon:"work-zone"},
        {p:"p4", title:"Cảm biến S-07 mất tín hiệu", meta:"Chất lượng dữ liệu · 20 phút", icon:"sensor"}
      ]
    },
    d2: {
      junction: "Nút H · ngã tư mô phỏng", phase: 2, remaining: 18,
      phases: [{name:"Pha 1 · Bắc–Nam", queue:14, green:32},{name:"Pha 2 · Đông–Tây", queue:27, green:28},{name:"Pha 3 · Rẽ trái", queue:9, green:12},{name:"Pha 4 · Đi bộ", queue:6, green:10}],
      suggestion: {title:"Kéo dài pha 2 thêm 8 giây", reason:"Hàng chờ Đông–Tây vượt ngưỡng 3 chu kỳ liên tiếp; nút G phía trước còn dư năng lực.", confidence:"0,71", source:"Controller trace · bản ghi mô phỏng"},
      trace: [12,14,17,21,24,27,25,27,29,27,26,27]
    },
    d3: {
      corridor: "Trục mẫu DPLA · 3 làn mỗi hướng", countdown: 42,
      vcForecast: "0,88", ratio: "31%", activeFrom: 18, activeTo: 31, segments: 48,
      log: [
        ["08:14:20","Bật làn ưu tiên đoạn 18–31","Bus 3 xe trong 90 s"],
        ["08:11:05","Cảnh báo trước 180 s","Làn/vị trí trống"],
        ["08:02:40","Tắt làn ưu tiên","V/C dự báo dưới 0,70"],
        ["07:56:10","Từ chối kích hoạt","Thiếu readback đèn"]
      ]
    },
    d4: {
      scenario: "Kịch bản B: kéo dài pha 2 tại nút H",
      compare: [
        {label:"Thời gian trễ TB", a:"86 s", b:"71 s", delta:"-17%", good:true},
        {label:"Hàng chờ tối đa", a:"27 xe", b:"21 xe", delta:"-22%", good:true},
        {label:"Tốc độ trung bình", a:"24,6 km/h", b:"26,1 km/h", delta:"+6%", good:true},
        {label:"Trễ người đi bộ", a:"38 s", b:"44 s", delta:"+16%", good:false}
      ],
      edgesB: {"g-h":.88,"h-i":1.02,"d-i":.96,"c-h":.85}
    },
    d5: {
      kpi: [
        {label:"Giảm thời gian trễ", value:"14,2", unit:"%", target:"Mục tiêu 15%"},
        {label:"Tỷ lệ chuyến đúng giờ", value:"82", unit:"%", target:"Mục tiêu 85%"},
        {label:"Đề xuất AI được duyệt", value:"63", unit:"%", target:"Theo dõi"},
        {label:"Sự cố xử lý < 10 phút", value:"91", unit:"%", target:"Mục tiêu 90%"}
      ],
      weeks: [4.1,5.0,6.2,6.0,7.8,8.9,9.5,10.8,11.2,12.9,13.6,14.2],
      target: 15, yearProgress: 64,
      summary: [
        "Thời gian trễ trong mạng mô phỏng giảm đều qua 12 tuần, gần chạm mục tiêu 15%.",
        "Trục G–H–I vẫn là điểm nghẽn chính vào giờ cao điểm sáng.",
        "Trễ người đi bộ tăng nhẹ ở kịch bản kéo dài pha, cần xem lại trước khi đề xuất."
      ]
    }
  };
})();
