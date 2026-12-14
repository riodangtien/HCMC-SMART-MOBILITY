# Thư viện thành phần

46 mẫu có tên và trạng thái dùng chung. [Catalogue máy đọc](../../apps/design-system/components.json) lưu mã, nhãn, nội dung mẫu và nhóm route để tham chiếu Phase 04.

| Nhóm | Số mẫu | Cấu hình cần giữ |
|---|---:|---|
| Điều khiển | 10 | Nút chính/phụ/icon, toggle, checkbox, radio, dropdown, slider, tab, tìm kiếm |
| Thông tin | 10 | KPI, status/priority badge, cảnh báo, đề xuất AI, thẻ dữ liệu, so sánh, bảng, tooltip, legend |
| Giao thông | 8 | Trạng thái, legend dòng xe, làn, đèn, xe, tuyến, dự báo, timeline |
| AI | 6 | Gợi ý, độ tin cậy, giải thích, trạng thái dự báo, model, chất lượng dữ liệu |
| Quyền riêng tư | 5 | Consent, thông tin phạm vi, nhật ký, xóa, xác minh mock |
| Hệ thống | 7 | Loading, empty, error, offline, unavailable, blocked, success |

Mỗi mẫu có default, hover, focus, active, disabled, loading, error trong bộ chọn. Các điều khiển gốc có keyboard/focus và thuộc tính disabled ở mẫu khóa hoặc loading. Mẫu thông tin dùng viền, nhãn trạng thái và nội dung thay vì tạo nút giả. Đọc route dưới mẫu để biết contract tham chiếu. Preview là catalogue tương tác cục bộ.

KPI cần đơn vị, phạm vi và thời điểm. Gợi ý AI cần nguồn, lý do và độ tin cậy đã kiểm chứng. Bảng có caption/đầu cột. Tuyến giữ riêng ETA và interval. Consent mock cần scope và khả năng thu hồi trong backend khi tích hợp. Nhật ký và xóa toàn bộ còn chặn. Bản ghi rỗng, mất kết nối, thiếu khả năng và bị khóa cần lý do riêng.

[Thử các mẫu](../../apps/design-system/index.html#components) · [Đặc tả màn hình](PHASE_05A_SCREEN_REQUIREMENTS_CATALOG.md)
