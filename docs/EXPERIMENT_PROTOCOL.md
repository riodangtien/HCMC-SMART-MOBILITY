# Giao thức thí nghiệm

| Scenario | Chính sách | Trạng thái |
|---|---|---|
| S0 | Điều khiển cố định, nhu cầu/tuyến đối chứng | Fixture Phase 01, S0 tổng hợp Văn Thánh Phase 02 |
| S1 | S0 + tín hiệu thích ứng bằng AI | Cấu hình kế hoạch |
| S2 | S1 + gợi ý tuyến và giờ xuất phát | Cấu hình kế hoạch |
| S3 | S2 + ưu tiên chuyến đi và DPLA | Cấu hình kế hoạch |

Run ghép cặp cùng seed, nhu cầu, cấu hình nền và cửa sổ đo. Công bố phiên bản mạng, SUMO và mã nguồn, hash cấu hình, bước mô phỏng, số xe, tài nguyên, lỗi và KPI. Đóng băng bộ tham số trước chuỗi chính. Retry tạo run ID khác, giữ manifest lỗi và lý do loại.

LR `13 nêu kế hoạch 30 seed mỗi scenario, 120 lượt chính. Đây là thiết kế tương lai chờ duyệt. Phân tích độ nhạy mức tham gia và tách đóng góp của S1, S2, S3. Unit of analysis là run/seed, dùng effect size và CI, kiểm tra giả định trước paired t/Wilcoxon hay repeated measures/Friedman. Ghi biên không thua kém đã được duyệt trước H5.

Smoke Phase 01 chạy một mạng tổng hợp, cặp seed 42 chỉ để xác nhận tái lập kỹ thuật. Hai chạy khác run ID, so nội dung KPI và hash đầu vào; runtime/RAM là phép đo môi trường. [KPI](KPI_DEFINITIONS.md). [Nguồn](REFERENCES.md).

S0 Phase 02 là bài thử kỹ thuật trên các nấc tải, không đưa vào chuỗi 120 lượt. Xem [phương pháp KPI](../research/S0_KPI_METHOD.md) và [benchmark](../reports/phase02/SIMULATION_BENCHMARK.md).
