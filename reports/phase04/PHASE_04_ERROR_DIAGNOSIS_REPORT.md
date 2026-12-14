# Chẩn đoán lỗi Phase 04

| ID | Mức | Hiện tượng và nguyên nhân | Phạm vi |
|---|---|---|---|
| R04-01 | P1 | Ngắt worker, API báo FAILED nhưng SUMO vẫn còn sau 10 s. Subprocess Windows không tự kết thúc khi mất process cha. PID 4692 có working directory khớp chính xác run thử bị lỗi. | Worker, cleanup tiến trình |
| R04-02 | P1 | CHECK_SYSTEM trả exit 0 khi dùng cổng 8126 trong lúc hồ sơ PID thuộc backend ở 8000. Điều kiện cũ chấp nhận PID đúng nhưng bỏ qua cổng đã bind. | Python launcher và PowerShell readiness |
| R04-03 | P2 | Reconnect có tuổi event p95 khoảng 9,9 s khi client sync ngừng đọc. Phân rã thấy khoảng 10 s nằm ở lệnh đóng socket cũ, handshake mới dưới 16 ms. Client đầy receive queue nên close chờ hết timeout mặc định. | Đo WS, quản lý kết nối |
| R04-04 | P2 | Console chỉ hiện run ID trong replay và không cập nhật trực tiếp nhịp RUNNING theo event. Node log cũng dựng lại toàn bộ theo từng event. | Research Console |
| R04-05 | Kiểm thử | Poll mức 60 ms trong chuỗi fault dài đụng rate limit 240/phút, script đọc JSON lỗi như trạng thái run. | Công cụ nghiệm thu, rate limit đang hoạt động |
| R04-06 | P2 | Khi gọi START qua wrapper thu stdout/stderr, backend đã bind nhưng wrapper chờ EOF quá 35 s. Tiến trình nền giữ pipe của phiên gọi. | Runner Windows và tích hợp automation |

Ghi mẫu trước sửa trong `before/reconnect-metrics.json`, `fault.log`, `orphan-cleanup.log`, `launcher-wrong-port-before.log`, `fault-retry.log`. Không suy ra lỗi data loss từ tuổi message khi các sequence đã được kiểm. [ASGI WebSocket disconnect](https://asgi.readthedocs.io/en/latest/specs/www.html#disconnect-receive-event)
