# Bảng kiểm thử backend

Mở `http://127.0.0.1:8000/` khi chạy launcher mặc định. Trang có health, lựa chọn mạng/kịch bản/seed/tải/forecast, bật tắt domain stream, start/cancel, progress, WebSocket, fallback polling, KPI, chọn replay lịch sử và tải ZIP. Màn trạng thái xử lý lỗi/blocked bằng reason backend. Tất cả nút dùng API thật, bảng KPI không điền từ tài liệu gốc.

Screenshot trong `work/screenshots` do trình duyệt Chrome headless mở localhost, tương tác Start, nhận terminal và đọc KPI, rồi vào replay và Swagger. `browser-verification.json` ghi tình trạng. Đây là technical console trước Dashboard chính thức và có giao diện khác scope các wireframe nghiên cứu.
