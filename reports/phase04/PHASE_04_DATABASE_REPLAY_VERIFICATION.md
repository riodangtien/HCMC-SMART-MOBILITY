# SQLite, restart, replay và export

SQLite v1/WAL, job state và checkpoint được đọc từ backend. Khóa metadata bằng transaction riêng làm POST run nhận 503 và danh sách job giữ nguyên. Worker crash và SUMO disconnect đều trả FAILED, giữ artifact dở dang. Windows Job Object thu hồi SUMO thuộc worker khi worker bị ngắt. Cancel job đã COMPLETED trả 409, còn cancel trong lúc chạy trả CANCELLED.

Đã chạy STOP rồi START thật, đối chiếu cùng run_id và SHA manifest, replay verified và export ZIP có SHA header cùng checksum nội bộ. Tệp trip của riêng lượt thử được chuyển tạm để xác minh missing-artifact trả 409 rồi trả byte cũ về vị trí. Bài crash-restart riêng phân loại FAILED/INTERRUPTED và chứng minh job tiếp theo hoàn thành. Không ghi đè dữ liệu lịch sử.

Minh chứng `fault-results.json`, `crash-recovery/recovery-results.json`, `launcher-restart.json` và `export-after-restart.zip`.
