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
| Tích hợp (07) | Trang `/ui/` với tình trạng backend và chế độ trình bày một nút: chạy cặp SUMO cùng mạng, seed, tải, rồi hiện what-if, trạng thái bằng chứng, liên kết Twin và ZIP | LIVE SIMULATION |

## Vẫn chặn (không hoàn thiện được bằng code)

H30/H60, khoảng tin cậy ETA và thẻ "ổn định nhất", DPLA và S3 trên Văn Thánh, D4, VNeID thật, camera, đa phương thức C5, triển khai nhiều người dùng ngoài localhost. Mỗi mục giữ mã lý do từ backend.

## Kiểm tra

Xem bảng kết quả trong PR và `TEST_REPORT` của lần chạy Windows. Test mới: `tests/test_phase05c_ui.py` (Playwright, tự bỏ qua khi máy không có Playwright), `test_mock_incident_flow`, `test_phase04_database_upgrades_in_place`, `test_run_history_reads_verified_kpi`, `test_kpi_summary_names_vehicle_delay_basis`.
