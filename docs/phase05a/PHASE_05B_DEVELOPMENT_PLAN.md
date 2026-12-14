# Kế hoạch Phase 05B · chờ phê duyệt

Mục tiêu của Phase 05B là đặc tả tương tác và dựng nguyên mẫu cho năm Dashboard và mười màn hình Citizen App trên nền Phase 05A. Nền tảng authoring dùng Figma khi có quyền; có thể chọn prototype cục bộ theo quyết định phê duyệt. Tiếp tục dùng contract Phase 04, đúng loại nguồn và phạm vi mạng. Điểm dừng là bàn giao nguyên mẫu kiểm tra được và ma trận đối chiếu, trước triển khai sản phẩm.

| Thứ tự | Công việc | Tiêu chí trước bước tiếp |
|---:|---|---|
| 1 | Chốt theme, token, 15 icon, chuyển động P0, công cụ và môi trường thử | Ghi nhận người duyệt, phiên bản và ràng buộc |
| 2 | Mapping D1–D5/C1–C10 từ catalog sang component, dữ liệu mẫu và trạng thái | Chỉ rõ nguồn, thiếu dữ liệu, quyền riêng tư, và phần chờ |
| 3 | Wireframe D1–D5 ở 16:9, D5 nền sáng, sau đó prototype live/replay và các ca thiếu | D1 60%, D3/D4 nhận đúng phạm vi; demo có nhãn |
| 4 | Wireframe C1–C10, ưu tiên consent, route, lock làn, quyền riêng tư, accessibility | 390 × 844 pt, vùng chạm 48 pt, kiểm moving/unknown/parked |
| 5 | Kiểm review từng tác vụ, tài liệu handoff và evidence | Contrast, focus, VoiceOver/NVDA hoặc công cụ tương ứng, resize, reduced motion, review nguồn và trạng thái |

Duy trì separation giữa analytics mô phỏng và quyền riêng tư cấp chuyến. Chỉ dùng dữ liệu tạo riêng cho prototype hoặc truy xuất đúng từ Phase 04. Tích hợp Unity, VNeID thật, thay đổi thuật toán điều phối hoặc mở internet phải có phạm vi và duyệt riêng.

[Catalog](PHASE_05A_SCREEN_REQUIREMENTS_CATALOG.md) · [Hạng mục chờ](PHASE_05A_REMAINING_BLOCKERS.md)
