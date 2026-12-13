# Hợp đồng dữ liệu routing v3

`simulation/scenarios/routing-replay-contract-v3.json` khai báo query, kết quả, route, card, manifest và event. Query chứa ID, origin/destination edge tổng hợp, departure_s và snapshot_s trên đồng hồ mô phỏng, vehicle type, policy/preference, version và hash mạng, forecast version, road mode, detour, data quality, scenario. Không có trường nhận định danh thật.

Manifest v3 định danh S2-ROUTING-PILOT, routing vs signal policy, demand checksum, seed, participation, compliance, runtime config, model, bytes SHA-256 của từng stream và mã nguồn runtime. Bản ghi route giữ mã lý do, đề xuất và đường quan sát lại sau update, ETA và source từng đoạn. Bản ghi thất bại có thể thiếu KPI/snapshot nhưng giữ lỗi và chỉ xác minh artifact còn đọc được. Manifest v1/v2 có đường đọc legacy để chuyển trình replay gốc; v2 schema giữ nguyên.

Trả status UNREACHABLE với danh sách rỗng nếu query hợp lệ nhưng không có đường. Status BLOCKED ở thẻ ổn định khi chưa hiệu chuẩn. Version catalog lên 3, giữ S0, S1, S1-MULTI, S0-FIXTURE, S1-FIXTURE, S2 và S3. S2 đầy đủ vẫn planned.
