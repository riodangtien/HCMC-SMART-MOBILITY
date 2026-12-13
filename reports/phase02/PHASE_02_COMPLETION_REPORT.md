# Bàn giao Phase 02 · HCMC Smart Mobility

**Nền tảng S0 đã chạy và tái lập.** Hành lang Văn Thánh được ghi **PROVISIONAL**. Mạng gồm 1.016 nút, 1.942 cạnh có hướng, 52 bộ điều khiển tín hiệu cố định và 77 detector E2. Dữ liệu mạng từ OpenStreetMap có ghi công; đội xe, nhu cầu và kịch bản giờ là giả định tổng hợp.

**5.000 chuyến là mức cao nhất đạt cổng benchmark.** Cả 5.000 chuyến hoàn thành, có 34 lượt teleport và 0 xe liên quan va chạm. Nấc **10.000 FAIL** với 6.045 chuyến hoàn thành và 410 lượt teleport; dữ liệu không đạt được giữ toàn bộ. Hai lần chạy 100 chuyến cùng seed 42 trùng KPI, bảng dữ liệu và replay; seed 73 tạo lịch nhu cầu khác. Bộ kiểm thử cuối **14/14 PASS**.

| # | Tiêu chí Phase 02 | Trạng thái | Bằng chứng |
|---:|---|---|---|
| 1 | Giữ bộ test Phase 01 | PASS | 5/5 trước thay đổi, có trong regression cuối |
| 2 | Mạng nghiên cứu hoặc nguyên mẫu có phạm vi | PASS | Văn Thánh provisional, 7 vị trí khảo sát / 5 trục |
| 3 | Nguồn, giấy phép và metadata | PASS | Raw OSM, timestamp, hash, ODbL và truy vấn |
| 4 | Mạng SUMO hoạt động hợp lệ | PASS | Kiểm tra chiều, lớp, pha, tuyến; headless chạy |
| 5 | Bốn loại phương tiện | PASS | Xe máy, ô tô, xe buýt, cấp cứu giả lập |
| 6 | Sinh nhu cầu | PASS | 4 profile và 6 nấc, seed và nguồn giả định |
| 7 | S0 chạy | PASS | S0 tín hiệu tĩnh, 100–5.000 đạt cổng benchmark |
| 8 | TraCI đọc xe | PASS | Tiến bước, snapshot v1, trạng thái đèn và sự kiện |
| 9 | KPI có kiểm thử | PASS | Công thức, cohort, null và giới hạn |
| 10 | CSV/JSON/Parquet | PASS | 7/7 bảng đọc lại ở cả 100 và 5.000 |
| 11 | Đồ thị từ dữ liệu đo mô phỏng | PASS | 6 biểu đồ, 3 lớp bản đồ thematic |
| 12 | Tái lập | PASS | Hash network, hai run seed 42, đối chiếu seed 73 |
| 13 | Benchmark hiệu năng có minh chứng | PASS | Đã đo cả 6 nấc; **cổng tải 10.000 FAIL**, không loại khỏi bảng benchmark |
| 14 | Snapshot phục vụ Digital Twin | PASS | Schema, sequence, entity, XY, heading, speed, signal |
| 15 | Unit/integration test | PASS | 14/14, gồm lỗi input, kết nối, thời gian và cohort |
| 16 | Tài liệu giới hạn | PASS | PROVISIONAL, chưa hiệu chỉnh, TTI/V-C N/A |
| 17 | Git và nhật ký | PASS | Commit M02.1–M02.8 cục bộ; không tạo remote |
| 18 | Bàn giao Phase 03 | PASS | Kế hoạch AI, graph, feature, chia thời gian |

**18/18 tiêu chí kỹ thuật có minh chứng (100%)**. Tiêu chí 13 yêu cầu *đo* benchmark, không yêu cầu mọi nấc *đạt cổng*. Bảng benchmark giữ nguyên nấc FAIL. Xác nhận của GVHD và dữ liệu quan sát là bước còn mở cho hiệu chỉnh thực địa, không được suy ra từ trạng thái kỹ thuật. Không triển khai AI, dashboard, ứng dụng công dân hay Unity realtime. Không chạy 120 lượt chính hoặc công bố tỷ lệ giảm ùn tắc.

## Tệp bàn giao

- [GIS](GIS_DATA_REPORT.md) · [Network](NETWORK_VALIDATION_REPORT.md) · [Vùng nghiên cứu](../../outputs/phase02-final-plots/study-area.png)
- [Nhu cầu](TRAFFIC_DEMAND_REPORT.md) · [Đội xe](VEHICLE_MODEL_REPORT.md) · [Baseline S0](S0_BASELINE_REPORT.md)
- [KPI](KPI_VALIDATION_REPORT.md) · [Benchmark](SIMULATION_BENCHMARK.md) · [Tái lập](REPRODUCIBILITY_REPORT.md) · [Kiểm thử](PHASE_02_TEST_REPORT.md)
- [Điều kiện còn lại](REMAINING_BLOCKERS.md) · [Kế hoạch AI Phase 03](PHASE_03_AI_DEVELOPMENT_PLAN.md) · Bằng chứng cục bộ trong `outputs/` và ZIP bàn giao
