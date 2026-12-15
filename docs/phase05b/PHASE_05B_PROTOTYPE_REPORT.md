# Phase 05B · Nguyên mẫu Product UI/UX

Ngày 2026-12-15. Chủ dự án duyệt hướng Soft UI của Phase 05A ("dùng phong cách thiết kế đó để làm cho dự án") và giao 05B: năm Dashboard và mười màn hình Citizen App. Nền tảng authoring là prototype HTML cục bộ (Figma vẫn BLOCKED theo 05A). Mọi số liệu là dữ liệu tạo riêng cho prototype, gắn nhãn DEMO, không phải kết quả thực nghiệm.

## Mở và dùng

| Ứng dụng | Đường dẫn | Ghi chú |
|---|---|---|
| Dashboard D1–D5 | `apps/dashboard/index.html#d1` … `#d5` | Khung 16:9, nền tối; D5 tự chuyển nền sáng. Bộ chọn "Trạng thái dữ liệu" đổi mọi panel sang Loading, Empty, Error, Offline, Unavailable, Blocked |
| Citizen App C1–C10 | `apps/citizen-app/index.html#c1` … `#c10` | Mười khung 390 × 844, công tắc "Xe đang di chuyển", "Chữ 150%", nền tối |
| Lớp Soft UI dùng chung | `apps/design-system/soft-ui.css` | Tách từ preview 05A; nạp sau `tokens.css` |

Không cần mạng, server hay cài đặt: mở file bằng trình duyệt.

## Ánh xạ Dashboard

| ID | Thành phần đã dựng | Nhãn nguồn | Phần thiếu xử lý thế nào |
|---|---|---|---|
| D1 | Bản đồ nhiệt mạng ~60% chiều ngang, chú giải 4 trạng thái + "chưa rõ", 4 KPI có chênh lệch, hàng chờ cảnh báo P0→P4 có hình và chữ | RECORDED REPLAY, DEMO | Toàn thành phố: thẻ UNAVAILABLE |
| D2 | Vòng tín hiệu (pha, giây còn lại), hàng chờ theo pha, xu hướng 12 chu kỳ, thẻ đề xuất AI có lý do, tin cậy, nguồn; "Mô phỏng trước" hoạt động, "Áp dụng" khóa có giải thích | RECORDED REPLAY, DEMO | Camera và queue live: UNAVAILABLE |
| D3 | Strip map 48 đoạn × 3 làn, làn ưu tiên sọc tím, đếm ngược cam, V/C dự báo H15, tỷ lệ ưu tiên, nhật ký quyết định | DEMO (fixture tổng hợp), RECORDED REPLAY | Văn Thánh: BLOCKED |
| D4 | Hai pane A/B cùng mạng, nút đang can thiệp nổi bật, timeline chung, tốc độ phát lại, 4 thẻ chênh lệch KPI có mũi tên và chữ "tốt hơn/kém hơn" | RECORDED REPLAY, DEMO | Khung 3D 45° và Unity: UNAVAILABLE, thay bằng 2D |
| D5 | Nền sáng, 4 KPI có mục tiêu, đường 12 tuần có vạch mục tiêu, vòng tiến độ năm, bản đồ cải thiện, tóm tắt AI 3 câu | DEMO | Chuỗi tuần, mục tiêu năm: UNAVAILABLE; tóm tắt ghi "chưa xác minh" |

## Ánh xạ Citizen App

| ID | Thành phần đã dựng | Ràng buộc giữ |
|---|---|---|
| C1 | Huy hiệu xác minh mock, ba công tắc đồng thuận có giải thích riêng, chế độ khách, nhắc thu hồi | Không VNeID, CCCD, OTP thật |
| C2 | Bản đồ nhỏ nhà ↔ cơ quan, giờ nên đi, lý do dự báo, ba lối tắt lớn, thời điểm cập nhật, tab bar | Lịch trình là DEMO |
| C3 | Ba thẻ tuyến; thanh dời giờ ±30 phút có lý do thay đổi theo giá trị | Ổn định nhất và CO₂: UNAVAILABLE; quãng đường ghi "proxy" |
| C4 | Nền tối cố định, chữ lớn, dải làn tím, đếm ngược cam, cảnh báo; nút chi tiết khóa khi đang di chuyển hoặc chưa xác nhận dừng | DPLA thật BLOCKED |
| C5 | Timeline xe máy → P+R → metro → đi bộ, chặng hiện tại nổi bật, mẹo chuyển chặng | Chỗ trống, lịch metro: UNAVAILABLE |
| C6 | Bộ lọc, thẻ ùn tắc/ngập/sự cố với vị trí, thời lượng, gợi ý vòng | Thiếu thời lượng hoặc đường vòng thì ghi rõ |
| C7 | Vòng điểm chuyến, 5 cấu phần, giải thích P2, phản hồi theo chuyến | Thời gian tiết kiệm: UNAVAILABLE; điểm hết hạn theo chuyến |
| C8 | Ba dòng dữ liệu có mục đích, phạm vi, thu hồi; xóa lịch trình (mock) có kết quả | Nhật ký truy cập và xóa toàn bộ: BLOCKED |
| C9 | Xem trước, chữ 150%, đọc thành tiếng, tương phản cao (bỏ bóng, viền 2 px), giảm chuyển động, yêu cầu hỗ trợ mock | Giọng đọc phụ thuộc thiết bị |
| C10 | Ô ảnh tổng hợp, 6 loại sự cố bằng icon (radio), vị trí DEMO; nút gửi khóa | Tiếp nhận: DEFERRED |

## Kiểm tra

| Kiểm | Kết quả | Nhãn |
|---|---|---|
| `python -m scripts.check_phase05b` | 5 dashboard, 10 màn hình, nhãn nguồn thuộc tập cho phép, 26 icon tồn tại, không tải tài nguyên ngoài | VERIFIED IN TEST |
| `python -m scripts.check_phase05a` (token v1.1.0 có bóng theo theme) | 30 cặp tương phản đạt | VERIFIED IN TEST |
| Tương phản thêm cho 05B: focus/mutedSurface 5,16 (sáng) và 8,31 (tối); muted trên mặt nổi 5,78/9,54 | Đạt 4,5:1 | VERIFIED IN TEST |
| Chromium (Playwright) D1–D5 ở 1600 × 900 và 390 px, chữ 200%; Citizen ở 1500 px, 390 px, chữ 150% | Không lỗi console, không ảnh hỏng, không tràn ngang | VERIFIED IN TEST |
| Bảy trạng thái dữ liệu trên Dashboard, khóa C4 khi di chuyển/chưa dừng | Hoạt động đúng | VERIFIED IN TEST |
| Trình đọc màn hình, thiết bị thật, thử với người dùng | Chưa làm | NOT VERIFIED |

## Giới hạn và bước sau

- Prototype đọc dữ liệu DEMO trong `dashboard-data.js`/`citizen.js`, chưa nối `/v1/dashboard/{1..5}` và `/v1/citizen/{1..10}`. Nối API là bước 05C, cần backend chạy được ngoài máy hiện tại (AUD-01 trong audit).
- Bản đồ là mạng tổng hợp 15 nút, không phải địa lý TP.HCM.
- 15 icon đề xuất và nhấp P0 vẫn chờ duyệt như 05A; prototype không dùng nhấp nháy.

[Catalog màn hình](../phase05a/PHASE_05A_SCREEN_REQUIREMENTS_CATALOG.md) · [Kế hoạch 05B](../phase05a/PHASE_05B_DEVELOPMENT_PLAN.md) · [Phụ lục Soft UI](../phase05a/PHASE_05A_SOFT_UI_ADDENDUM.md)
