# Kiểm chứng runtime Phase 04

Đợt 14/12/2026 chạy trên Windows và loopback 127.0.0.1:8000. Nhánh tiếp nhận sạch ở `a8fed11`. Chạy launcher và các app thật bằng một thư mục DB nghiệm thu riêng. Hai lượt tái hiện WebSocket trước sửa dùng backend có sẵn và được giữ lại. Các bài thử dừng process chỉ nhắm vào cây tiến trình của lượt nghiệm thu.

| Thành phần | Kiểm chứng | Kết quả |
|---|---|---|
| Windows / CPU / RAM | Build 26300, 6 lõi/12 luồng, 17.026.105.344 B tổng, 4.822.372.352 B khả dụng lúc lấy mẫu | PASS |
| Python và thư mục | Python 3.12.15 trong `.runtime/phase03c-dl`, venv và thư mục runtime đúng | PASS |
| Dependency | SUMO, TraCI, sumolib 1.29.0, FastAPI 0.168.0, Uvicorn 0.56.0, Pydantic 2.14.4, pytest 9.2.0 | PASS |
| SQLite / permission | 3.53.1, schema 1, WAL, quick_check ok, ghi/xóa đúng file probe tạm | PASS |
| Network / model | 51 file digest registry pin, V2 và fixture khớp network SHA, 7 tệp mạng fixture đúng SHA | PASS |
| Biến môi trường | Phạm vi đường dẫn dữ liệu nghiệp vụ biến hóa theo cấu hình project, endpoint live hoạt động | PASS |
| Cổng và FastAPI | Listener 127.0.0.1:8000, readiness đúng instance, Swagger render và OpenAPI JSON thực | PASS |
| Phạm vi chưa được duyệt | S3 Văn Thánh, D4, H30/H60, ETA interval 90% và định danh thật | BLOCKED |

Minh chứng `environment.json`, `launcher-guards.json`, `launcher-restart.json` và dữ liệu HTTP/WebSocket trong thư mục evidence. Các số về khoa học vẫn chỉ áp dụng phạm vi mô phỏng.
