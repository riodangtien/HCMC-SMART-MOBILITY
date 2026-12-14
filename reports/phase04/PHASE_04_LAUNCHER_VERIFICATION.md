# Nghiệm thu launcher Windows

Thực hiện CHECK_SYSTEM, START_BACKEND và STOP_BACKEND thật, gồm gọi từ ngoài repo. CHECK dùng đúng Python dự án, SUMO, model registry, database và port. START chờ health READY đúng PID đã định danh. Đã kiểm tra gọi START khi đúng instance đang chạy và giữ nguyên instance.

Các thử nghiệm âm: Python path không tồn tại bị từ chối. Một listener TCP thử nghiệm giữ cổng riêng làm START trả 3 và listener vẫn kết nối được. Với cùng data root, CHECK đổi HCMC_PORT sang 8126 trả 3 khi backend thực đang ở 8000. STOP chỉ gửi marker cho process có PID, thời điểm tạo và command line đã xác minh. Sau STOP, HTTP không kết nối được, DB/run còn đọc lại qua lần khởi động tiếp theo.

Minh chứng `launcher-guards.json`, `launcher-wrong-port-before.log`, `launcher-wrong-port-after.log`, `launcher-restart.json`. Khi cần trình diễn lại, chạy [START_BACKEND.bat](../../START_BACKEND.bat) rồi mở `http://127.0.0.1:8000/`.
