# Bàn giao AI · Phase 02

Repo `C:/Users/Admin/Documents/Codex/HCMC-SMART-MOBILITY`, nhánh main. Đọc AGENTS, PROJECT_STATUS, TASK_BACKLOG, docs/RESEARCH_SCOPE_DECISIONS và reports/phase02 trước khi lập trình. Commit của các run nghiệm thu là `3234095`. Commit hồ sơ bàn giao lấy bằng `git rev-parse HEAD`.

- Phase 01 đã được người dùng nghiệm thu. Phase 02 dựng mạng SUMO nguyên mẫu Văn Thánh **PROVISIONAL** từ OpenStreetMap và chạy S0 bằng nhu cầu tổng hợp. Chưa có dữ liệu quan sát được duyệt, nên không tuyên bố hiện trạng xác thực.
- Mạng v2 lưu cục bộ trong `datasets/processed/van-thanh-v2`. Raw XML ở `datasets/raw/van-thanh.osm.xml`, metadata ở `datasets/metadata/van-thanh-study.json`; lấy lại được từ ZIP bàn giao. Không thêm raw/caches/outputs vào Git.
- Chạy `services.simulation.engine`. `scripts.compare_s0` xác nhận hai run dùng seed 42. Test 14/14; SUMO headless Linux/Windows khác chưa xác minh ngoài máy hiện tại. TraCI loopback trong Codex cần phê duyệt theo lệnh nếu bị chặn.
- Benchmark tốt nhất qua cổng là 5.000 chuyến, 34 teleport. 10.000 FAIL và chỉ 6.045 hoàn thành. Không loại 3.955 chuyến chưa xong khỏi bảng cohort.
- AI: graph 1.016 node, 1.942 edge, 2.926 adjacency, đặc trưng theo phút. Handoff ở `outputs/phase02-forecast-handoff`. Phân chia 5 phút 37/9/9, horizon 15 phút thiếu validation/test trên một run. Kế hoạch trong `reports/phase02/PHASE_03_AI_DEVELOPMENT_PLAN.md`.
- Chờ người dùng nghiệm thu Phase 02 và đồng ý bước tiếp. GVHD cần xác nhận địa bàn, nguồn và cách kiểm chứng trước thực nghiệm hiện trường. Chưa triển khai AI, VNeID thật, Unity realtime hoặc 120 lượt chính.
