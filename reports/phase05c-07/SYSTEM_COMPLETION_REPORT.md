# Phase 05C, 06, 07 · Hoàn thiện hệ thống

Ngày 2026-12-15. Chủ dự án yêu cầu hoàn thiện hệ thống (không phải viết báo cáo khoa học) và chọn Digital Twin 3D chạy trên trình duyệt thay cho Unity. Mọi số liệu vẫn là SIMULATED trên mạng và nhu cầu SYNTHETIC/PROVISIONAL; định danh là mock.

## Mở hệ thống

`START_BACKEND.bat` khởi động backend rồi mở `http://127.0.0.1:8000/ui/`.

| Trang | Đường dẫn | Dữ liệu |
|---|---|---|
| Trung tâm hệ thống, chế độ trình bày | `/ui/` | `/health/ready`, `/v1/catalog`, `POST /v1/runs`, `/v1/twin/what-if`, `/artifacts`, `/export` |
| Dashboard D1–D5 | `/ui/dashboard/` | Sự kiện SUMO trực tiếp (WebSocket) hoặc bản ghi đã kiểm checksum |
| Citizen App | `/ui/citizen-app/app.html` (10 khung: `/ui/citizen-app/`) | Phiên mock, routing, giờ đi, DPLA, CMS, phản ánh |
| Digital Twin 3D | `/ui/twin/?run=<id>` | Hình học làn/nút SUMO, `vehicle_snapshot`, `signal_state`, `traffic_classification`, `forecast_prediction` |

## Đã làm

| Hạng mục | Nội dung | Nhãn |
|---|---|---|
| Phản ánh sự cố (05C) | Bảng `mock_incidents` (migration v2, nâng cấp tại chỗ từ v1), `POST/GET /v1/mock/incidents`, `POST /v1/mock/incidents/{id}/status`. Cần phiên mock, chặn số điện thoại/email/số giấy tờ, kiểm `edge_id` có trong mạng, không chuyển ra ngoài. C10 gửi thật, D3 tiếp nhận/bỏ qua | MOCK |
| Citizen App điều hướng (05C) | `app.html`: một điện thoại, định tuyến theo hash, tab bar, nút quay lại, menu "Tôi" | LIVE khi qua backend |
| Thay DEMO bằng dữ liệu thật (05C) | D1 hàng cảnh báo (safety_event, cảnh báo làn, đoạn CONGESTED, phản ánh); D2 hàng chờ theo đoạn từ `vehicle_snapshot`; D3 đếm ngược từ `lane_snapshot`; `kpi_summary.vehicle_delay_basis` để S0/S1 hiện trễ xe từ SUMO timeLoss mà không trộn định nghĩa | LIVE SIMULATION / RECORDED REPLAY |
| Xu hướng D5 (05C) | `GET /v1/research/run-history`: KPI từng lượt đã hoàn tất, đọc từ bản ghi đã kiểm; D5 gom theo kịch bản, mạng, tải và vẽ xu hướng | RECORDED REPLAY |
| Digital Twin web 3D (06) | three.js 0.187.0 (MIT, đóng gói cục bộ tại `apps/vendor/three/`, không CDN). Mirror và Forecast; nội suy vị trí chỉ giữa hai khung cùng xe cách nhau ≤ 90 s; đọc replay có giãn cách để không vượt 240 request/phút; báo khi thiếu WebGL | LIVE SIMULATION / RECORDED REPLAY |
| So sánh what-if chuẩn hóa (07) | `/v1/twin/what-if` trả thêm `comparable`: thời gian đi, trễ người, trễ xe, tốc độ, tỷ lệ hoàn tất, teleport được ghép giữa các họ KPI. Hai bên khác khóa thì đánh dấu `DEFINITION_CHECK_REQUIRED` và UI không tính % thay đổi | RECORDED REPLAY |
| Camera công khai (07) | `GET /v1/cameras` và `/v1/cameras/{id}/snapshot`: camera của Sở Xây dựng TP.HCM quanh Văn Thánh, hiện ở D2 và trang chủ Citizen App. Chỉ hiển thị, không lưu, không đếm xe | OBSERVED |
| Tích hợp (07) | Trang `/ui/` với tình trạng backend và chế độ trình bày một nút: chạy cặp SUMO cùng mạng, seed, tải, rồi hiện what-if, trạng thái bằng chứng, liên kết Twin và ZIP | LIVE SIMULATION |

## Vẫn chặn (không hoàn thiện được bằng code)

H30/H60, khoảng tin cậy ETA và thẻ "ổn định nhất", DPLA và S3 trên Văn Thánh, D4, VNeID thật, đếm xe từ camera (cần văn bản cho phép), đa phương thức C5, triển khai nhiều người dùng ngoài localhost. Mỗi mục giữ mã lý do từ backend.

## Kiểm tra

### Máy Windows, commit fa5a9ae (VERIFIED IN TEST, 2026-12-15)

- pytest đầy đủ trong env `.runtime/phase03c-dl`: 242 passed, 1 skipped (test Playwright, máy không có Playwright Python).
- `/ui/`: backend READY, 7/7 mục kiểm. Không có lỗi console ngoài cảnh báo WebGL SwiftShader; không có 429 hay 4xx/5xx.
- Research Defense, seed 96905, SUMO thật, cả hai bản ghi VERIFIED:
  - Fixture S0 so với S3 đầy đủ (24 s): thời gian đi TB 90,1 → 80,3 s (−10,9%), trễ người 97.679 → 69.713 người·s (−28,6%), trễ xe 24.640 → 19.184 s (−22,1%), tốc độ mạng 8,2 → 9,7 m/s. Cùng định nghĩa. SYNTHETIC, một cặp seed, không phải kết luận thống kê.
  - V2 S0 so với S2 định tuyến (39 s): thời gian đi 200,9 → 201 s; trễ xe khác định nghĩa (time loss hoàn tất ↔ cận dưới mọi chuyến) nên không tính %.
- Digital Twin: S3-FIXTURE vẽ mẫu xe ẩn danh theo khung; S2-ROUTING có 2.048 forecast_prediction sau khi sửa phân trang, chế độ Forecast hiện 21 cột.
- D3: bảng diễn biến kích hoạt làn (NORMAL → cảnh báo 180 s → CLEARING → PRIORITY_ACTIVE → DEACTIVATION_WARNING → NORMAL).
- D2: S1-SINGLE trên V2 không phát `controller_decision` (chỉ `signal_state`); UI ghi đúng điều đó.

Lỗi tìm thấy khi chạy thật và đã sửa: phân trang replay theo loại dừng sớm (bộ lọc chỉ quét khoảng 4.096 dòng mỗi lần gọi), Twin bỏ xe không có `entity_id`, D3 chỉ hiện trạng thái cuối, what-if V2 thiếu chỉ số chung, ô KPI demo thiếu nhãn DEMO, lịch sử D5 thiếu KPI của S2.

Xem bảng kết quả trong PR và `TEST_REPORT` của lần chạy Windows. Test mới: `tests/test_phase05c_ui.py` (Playwright, tự bỏ qua khi máy không có Playwright), `test_mock_incident_flow`, `test_phase04_database_upgrades_in_place`, `test_run_history_reads_verified_kpi`, `test_kpi_summary_names_vehicle_delay_basis`.
