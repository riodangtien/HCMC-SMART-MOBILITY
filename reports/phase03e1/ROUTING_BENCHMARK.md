# Benchmark desktop

Python 3.12.15, SUMO 1.29.0, chạy CPU với dữ liệu cục bộ và loopback. Tập độc lập có 40 lượt. Các giá trị đỉnh bộ nhớ theo lấy mẫu, có thể bỏ qua đỉnh tức thời.

| Chỉ tiêu | Giá trị |
|---|---:|
| Wall-clock từng lượt | 1,56–23,40 s |
| Tổng wall-clock 40 lượt | 304,64 s |
| Peak SUMO RSS theo mẫu | 73.154.560 bytes |
| RAM host còn trống thấp nhất | 5.064.613.888 bytes |
| Payload theo lượt | 399.625–27.743.680 bytes |
| P95 query lớn nhất theo run | 11,19 ms |
| P95 inference/lô lớn nhất theo run | 12,27 ms |

Bốn lượt R3 V2 ghi 234 call inference thực và 6.000 request H5/H15 trong adapter. Kiểm tra support ghi 1.896/8.192 cơ hội cạnh-phút, và 6.075/181.286 vị trí cạnh sử dụng HistGB trong route cost R3 đã đề xuất. Tỷ lệ fallback khoảng 96,65% ở đơn vị vị trí cạnh theo log, có lặp lại cạnh giữa các truy vấn và không được hiểu là tỷ lệ xe nhận AI. Có lợi từ cache giá trị nền và route distance. Không suy hiệu năng toàn thành phố từ graph hoặc tải pilot.
