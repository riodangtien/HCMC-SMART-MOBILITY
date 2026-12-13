# Hợp đồng replay v2

Manifest version 2 định danh scenario, seed, plan hash, hash mạng, nguồn forecast, cutoff, trạng thái, lỗi và stream SHA-256 theo đường dẫn tương đối. Schema JSON có định nghĩa manifest, config, signal, snapshot, forecast, decision, KPI và event. Tại ranh giới dự án, giữ thứ tự timestamp, định danh site/movement/phiên và provenance. Số đo thiếu dùng null.

| Artifact | Nội dung |
|---|---|
| snapshots.jsonl | Snapshot thưa, entities tổng hợp có giới hạn mẫu |
| junctions/{site}/signal-timeline.jsonl | Pha, đèn, tuổi pha và thời gian còn lại đã đọc từ SUMO |
| junctions/{site}/closed-minutes.jsonl | Tốc độ/mật độ theo phút đóng, prediction, status, as-of, lý do thiếu |
| junctions/{site}/decisions.jsonl | Input, proposal, approval, execution và latency |
| events.jsonl | Xe rời, xe đến, teleport và collision theo bước |
| kpi.json và bảng CSV | Số mẫu, metric theo cohort, censoring, site, lane và loại xe |

Tool replay đọc đúng bản; manifest v1 nhận `LEGACY_READ_ONLY` và cần verifier của bản gốc. Với v2, xác thực graph hash nếu fixture đi kèm, từ chối đường dẫn thoát thư mục, xác minh hash và sự hiện diện stream bắt buộc cho run completed. Run failed cho phép stream thiếu và chỉ xác nhận artifact hiện có. FastAPI/React/Unity và chế độ bảo vệ có thể dùng cùng schema khi được phép triển khai. CLI hiện đọc artifacts cục bộ. Bản ghi mô phỏng và replay phải mang nhãn đúng nguồn.

Một số dòng decision dùng tag S0/S1 của bộ ghi Phase 03D. Khi nhập dữ liệu fixture, scenario canonical lấy từ manifest v2 S0-FIXTURE/S1-FIXTURE; giữ tag legacy để đọc được các bản ghi đã phát hành.
