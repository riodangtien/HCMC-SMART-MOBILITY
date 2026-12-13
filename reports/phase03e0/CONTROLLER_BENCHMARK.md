# Benchmark tài nguyên

Windows, Python 3.12.15, SUMO 1.29.0, host i5-12400F, RAM 16 GB, RTX 3050 6 GB đã đối chiếu hồ sơ preflight. Controller và model fixture chạy CPU. Không thay driver và không dùng VRAM như điều kiện chạy.

| Chỉ số pilot độc lập | Kết quả |
|---|---:|
| Wall-clock cho từng lượt | 3,63–7,88 s, trung bình 5,33 s |
| Tốc độ bước mô phỏng | 304,73–443,53 bước/s wall, trung bình 393,01 |
| SUMO RSS mẫu lớn nhất | 36.139.008 bytes |
| RAM host còn trống thấp nhất | 4.517.888.000 bytes |
| Dung lượng payload mỗi lượt | 2.828.353–6.147.292 bytes |
| P95 latency per-site lớn nhất | khoảng 0,83 ms |

RSS của SUMO lấy mẫu mỗi 10 giây mô phỏng; bộ nhớ process Python lấy mẫu theo phút mô phỏng. Đây là đỉnh theo mẫu, có thể bỏ qua đỉnh tức thời. Xem `fixture-run-kpis.csv` và `fixture-controller.csv`. Không suy chi phí 5–7 nút hay 5.000/10.000 chuyến từ tốc độ mạng nhỏ.
