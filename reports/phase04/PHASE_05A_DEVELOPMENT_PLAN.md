# Phase 05A chờ phê duyệt

Đối chiếu Ch. 5.2–5.7 và Hình 5.1–5.15 với tài liệu đề cương. Inventory dưới đây giữ mã màu, hình và font của Bảng 5.1–5.2 làm đầu vào kiểm tương phản trước khi phát triển design system. [Dashboard readiness](DASHBOARD_API_READINESS.md) · [Citizen readiness](CITIZEN_APP_API_READINESS.md)

| Nhóm | Token tham chiếu |
|---|---|
| Thương hiệu | Xanh chủ đạo `#0A6CFF`, nền tối `#0B1B3F`, nền sáng `#FFFFFF`, gợi ý AI `#7B3FF2`, cảnh báo `#FF7A1A` |
| Mức giao thông | Thông thoáng `#1FC7A6` nét liền, chậm `#FFC83D` gạch thưa, ùn tắc `#FF7A1A` gạch dày, tê liệt `#E5383B` chấm và icon |
| Ưu tiên nghiên cứu | P0 đỏ lục giác, P1 tím hình thoi, P2 xanh hình tròn, P3 `#6B8AB8` hình vuông, P4 `#9AA5B8` với nhãn thông thường |
| Chữ và số | Be Vietnam Pro cho tiêu đề, nội dung và chú thích. Roboto Mono cho tốc độ, thời gian và đếm ngược. |
| Lưới và biểu đồ | Dashboard 12 cột, 16:9. Mobile 390 × 844 pt, 4 cột. Kiểm chữ tiếng Việt, biểu đồ có đơn vị, lớp edge/junction/lane, tương phản và vùng chạm. |

1. Chốt visual identity riêng của đề tài và map token từ dữ liệu backend. Tránh nhận diện VNeID thật.
2. Dựng component states loading, empty, error, offline, stale, unavailable, live/recorded. Có label icon + text, focus, thao tác bàn phím, cỡ chữ, target chạm, reduced motion.
3. Tạo wireframes design-system và hai vòng thử usability trước khi xây UI đầy đủ. Định nghĩa criteria task completion, hiểu reason, phân biệt nguồn và consent.
4. Track A chuẩn bị tuyển 100–200 người trưởng thành, 5–10 phỏng vấn, quan sát aggregate. Giữ công cụ 03G, chốt câu hỏi, consent, retention và phê duyệt. Tạo persona/journey sau thu thật. Moodboard, Figma và 48 icon là đầu việc Phase 05A đã duyệt sau, chưa phải sản phẩm Phase 04.

Cổng chuyển giao: xác minh khả năng tái lập từ launcher, gói API examples và ảnh thật. Giữ nguyên đề cương và không xem số liệu trong báo cáo gốc là kết quả Track A.
