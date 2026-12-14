# Năng lực và lưu lượng người

C = 1.050 xe/giờ của mặt cắt main_e, giả định fixture có provenance. Không lấy công suất theo bề rộng hoặc từ speed. Công suất chưa xác minh ngoài mô phỏng. Storage proxy 32 xe 7,5 m là tham số khác với C.

V hiện thời = lượt xe duy nhất qua 3 loop head trong cửa sổ 120 giây quy ra giờ. Nhận diện mỗi chuyến một lần trong hành lang. Người = tổng occupancy của mọi lượt, kể cả chưa xác định cấp. Tử số chỉ P0–P2 còn hiệu lực. Thiếu occupancy hoặc tổng người bằng 0 làm tỷ lệ không xác định. Bus 24, xe máy 1, ô tô 2 hoặc 3, cứu thương 2 theo giả định. Sensitivity bus 10. V/C dùng sóng demand mỗi 60 giây theo slot D0 đã công bố trong 900 giây tiếp theo. Đây là ước lượng từ lịch synthetic, không dùng speed HistGB/STGCN và không quan sát tương lai SUMO.

Thống kê người theo mẫu số riêng, kèm số xe, mẫu chưa xác định và thiếu occupancy. Vehicle throughput và person throughput tính qua arrival hoàn tất trên thời gian mô phỏng thực. Nguồn `lane-timeline.jsonl`, `network-series.csv` và plan.
