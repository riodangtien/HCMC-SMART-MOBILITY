# Chạy Phase 04 trên Windows

Tại thư mục repo chạy `CHECK_SYSTEM.bat`. Sau đó chạy `START_BACKEND.bat`, launcher kiểm Python, model, SUMO, DB, port, mở trình duyệt khi health READY. Mở console tại `http://127.0.0.1:8000/`, hoặc Swagger tại `http://127.0.0.1:8000/docs`. Dừng bằng `STOP_BACKEND.bat`. Nếu port bị dùng bởi tiến trình khác, kiểm tra báo lỗi và dừng khởi động. Không tự chấm dứt process ngoài dự án.

Interpreter mặc định là `.runtime/phase03c-dl/Scripts/python.exe`. `HCMC_PYTHON` có thể trỏ tới Python dự án đã sync. Tùy chọn `START_BACKEND.bat -NoBrowser`, `HCMC_PORT` cho lượt test loopback riêng, `HCMC_DATA` cho database/run/log riêng. `.env.example` minh họa số liệu và paths, launcher đọc biến môi trường của tiến trình. Mạng và model Văn Thánh cần layout artifact đã đăng ký. Có thể chỉ định `HCMC_FIXTURE_NETWORK`, `HCMC_DEPARTURE_REFERENCE`, `HCMC_HISTORICAL_OUTPUTS` theo vị trí giải nén. Không sửa mạng hoặc policy qua API.

Trong trường hợp Windows từ chối chạy script do policy của máy, có thể chạy interpreter đã khóa trực tiếp với `python -m scripts.backend_server check|serve|stop` tại repo. Log mặc định ở `outputs/phase04-backend`.
