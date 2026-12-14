# Dataset shift và drift

`fixture-drift.csv` ghép cùng seed 94201–94203 và cùng t giữa S0 và S1/S2/S3-off/S3. Đo tốc độ qua vehicle-metres/vehicle-seconds đã ghi, thời lượng hiện diện, queue, occupancy, flow tổng, flow ưu tiên, unresolved, thiếu occupancy, V/C capacity tổng hợp và tỷ lệ. Báo số mẫu có/thiếu, median/p95, KS distance và Wasserstein. Chuỗi giây phụ thuộc mạnh. Các khoảng cách là mô tả, không dùng p-value hay kết luận nhân quả.

Residual tốc độ V2 validation → test có KS 0,0133 (H5) và 0,0210 (H15), Wasserstein 0,0728 và 0,1696 m/s. Độ phủ H15 giảm theo cửa sổ dự báo và hoàn cảnh, xem bảng horizon. S0–S3 fixture dùng graph khác, chưa có residual từ model V2. Dấu hiệu drift cuối cùng phải phân tầng network, version, tải, sensor, seed và mode; khi giảm coverage cần tăng mức cảnh báo và xem mẫu thiếu trước khi dùng threshold.
