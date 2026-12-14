# Recovery và sở hữu tiến trình

Một OS lease khóa backend theo data root. Worker giữ OS lease độc lập. Theo lần chạy, SQLite lưu worker PID và thời điểm tạo. Khi restart, active jobs cũ có cancel marker và metadata trạng thái FAILED với reason BACKEND_RESTART_INTERRUPTED. Backend giữ job queue chưa chạy, dừng claim mới đến khi worker lease cũ được giải phóng, và giữ nguyên mọi file đã ghi. Idempotency giữ nguyên run ID cũ, người vận hành dùng key mới để chạy lại.

Phép thử `scripts/verify_phase04_recovery.py` chỉ kết thúc tiến trình backend thử nghiệm riêng do chính script tạo, sau khi có checkpoint SUMO. Nó kiểm FAILED/INTERRUPTED, tệp lane timeline dở dang, request lặp sau restart và lượt kế tiếp hoàn tất. Gói evidence có kết quả và hai log process. STOP launcher dùng cơ chế shutdown file cho tiến trình đã xác minh PID/thời gian tạo, không áp lệnh kill theo tên.
