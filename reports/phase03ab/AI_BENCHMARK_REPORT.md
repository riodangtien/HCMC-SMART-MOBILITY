# Benchmark CPU và tài nguyên

i5-12400F, RAM máy nhìn thấy khoảng 15,86 GiB, RTX 3050 6 GiB không dùng. Trước batch còn 49.558.450.176 byte đĩa và 4.549.820.416 byte RAM khả dụng. SUMO chạy tuần tự; worker ở học máy tối đa 2, thread pool giới hạn 2. Dữ liệu Parquet nén ZSTD và file model nén. Không cài hoặc nâng gói trong phase.

| Horizon | Model | Fit (s) | Predict toàn batch test (s) | Median batch 512 (ms) | RSS fit mẫu max (MiB) |
|---:|---|---:|---:|---:|---:|
| 5 phút | Persistence | 0,0014 | 0,0011 | 0,38 | 862,0 |
| 5 phút | Historical Median | 0,0250 | 0,0274 | 1,75 | 864,7 |
| 5 phút | Ridge | 0,6076 | 0,0688 | 1,79 | 1067,6 |
| 5 phút | Random Forest | 9,0730 | 0,1290 | 13,18 | 964,6 |
| 5 phút | HistGB | 0,8711 | 0,0935 | 3,35 | 1006,4 |
| 15 phút | Persistence | 0,0015 | 0,0010 | 0,38 | 949,8 |
| 15 phút | Historical Median | 0,0197 | 0,0175 | 1,59 | 942,9 |
| 15 phút | Ridge | 0,3708 | 0,0438 | 1,83 | 1102,8 |
| 15 phút | Random Forest | 6,9971 | 0,1001 | 13,25 | 997,2 |
| 15 phút | HistGB | 0,6723 | 0,0673 | 2,12 | 1033,1 |

RSS lấy mẫu 40 ms trên tiến trình chứa cả dataset và các bảng, không phải chi phí riêng của estimator. Median latency từ 5 lần chạy, gồm trích cột và dự báo, chưa gồm API hoặc đọc đĩa. H15 HistGB mất khoảng 0,67 s fit và 2,12 ms mỗi batch 512, RF khoảng 7,00 s và 13,25 ms. Chi phí khác nhau vì mô hình và số cặp. Các run 5.000 lỗi chất lượng trước/sau có thể hoàn thành chạy dưới cổng phần cứng, không gán lỗi cho RAM.
