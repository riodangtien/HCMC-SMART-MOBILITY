# Benchmark mô phỏng tuần tự

**Cấu hình cuối** profile morning, seed 42, mạng v2, bước 1 s. Qua cổng khi hoàn thành ≥95%, teleport starts/trips ≤2%, 0 xe liên quan va chạm, wall ≤200 giây và output ≤200 MiB. Runner dừng nếu tài nguyên thấp hơn 1,5 GiB RAM khả dụng hoặc 10 GiB đĩa, hoặc RSS SUMO vượt 2 GiB. Các ngưỡng là điều kiện kỹ thuật cho benchmark, không phải chuẩn trị số giao thông.

| Chuyến | Hoàn thành | Chưa xong | Teleport | Va chạm (xe liên quan) | Bước | Wall (s) | Bước/s | RSS SUMO mẫu max (MiB) | Output (MiB) | Cổng |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 100 | 100 | 0 | 0 | 0 | 3.693 | 5,08 | 726,3 | 71,0 | 6,6 | PASS |
| 500 | 500 | 0 | 0 | 0 | 3.849 | 6,16 | 624,7 | 71,0 | 12,7 | PASS |
| 1.000 | 1.000 | 0 | 0 | 0 | 3.879 | 7,19 | 539,6 | 71,7 | 16,6 | PASS |
| 2.500 | 2.500 | 0 | 0 | 0 | 3.862 | 10,74 | 359,5 | 74,1 | 23,6 | PASS |
| 5.000 | 5.000 | 0 | 34 | 0 | 4.202 | 18,51 | 227,1 | 80,6 | 29,8 | PASS |
| 10.000 | 6.045 | 3.955 | 410 | 0 | 4.500 | 53,68 | 83,8 | 110,9 | 37,7 | FAIL |

**Mức cao nhất đạt: 5.000 chuyến.** 10.000 chạy tới giới hạn 4.500 s mô phỏng nhưng chỉ hoàn thành 60,45% và có 410 lượt teleport (4,10% so với số chuyến theo lịch). RAM khả dụng thấp nhất ở nấc này khoảng 3,86 GiB; không chạm ngưỡng cạn tài nguyên. Đây là giới hạn chất lượng của cấu hình và cửa sổ đo, không phải giới hạn phần cứng hay năng lực thực địa.

Lượt thăm dò trước đó giữ trong `phase02-bench-benchmark.json`. Nấc 500 có 6 lượt teleport, 12 lượt xe liên quan va chạm, và cảnh báo tau xe máy 0,95 s < bước 1 s. Sau khi điều chỉnh tương thích số học, giữ nguyên seed/profile/cổng rồi chạy lại. Tệp trước và sau không bị ghi đè. [SUMO Safety](https://eclipse.dev/sumo/docs/Simulation/Safety.html).

Wall gồm xử lý demand, SUMO/TraCI và export. RSS lấy mẫu mỗi 10 bước, không phải đỉnh chính xác cấp máy. MiB đầu ra không gồm manifest. Không chạy các nấc song song.
