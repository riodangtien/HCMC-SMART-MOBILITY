# Yêu cầu phần mềm

| ID | Yêu cầu | Giai đoạn và phép thử |
|---|---|---|
| SW-01 | Cài được Windows x64 bằng Python 3.12 riêng, uv khóa phụ thuộc | Phase 01, sync `--locked` và import |
| SW-02 | Mạng kiểm thử hư cấu có tín hiệu/xe, SUMO headless và TraCI nhiều bước | Phase 01, signal ID và cohort đầy đủ |
| SW-03 | Run ID duy nhất, seed, commits, fingerprint nguồn, lỗi, tài nguyên và KPI | Phase 01, manifest hoàn thành và manifest lỗi |
| SW-04 | Xuất CSV, JSON, Parquet và đọc lại | Phase 01, cùng nội dung khi đọc |
| SW-05 | Dữ liệu có lớp, nguồn và quyền sử dụng, tách khảo sát | Phase 01 lập schema; các nguồn thật chờ xác nhận |
| SW-06 | API và client dùng snapshot versioned, sequence tăng trong mỗi run | Đề xuất Phase 02+, test reconnect và snapshot cũ |
| SW-07 | Có trạng thái queued/running/completed/failed; retry tách run | Đề xuất Phase 02+, test idempotency và bất biến artefact |
| SW-08 | Kết quả mô phỏng chạy offline sau khi setup | Phase 01, uv `--offline --no-sync` và loopback |

Các mục SW-06/07 là thiết kế, chưa có dịch vụ. [API](API_SPECIFICATION.md) và [lộ trình](MASTER_ROADMAP.md).
