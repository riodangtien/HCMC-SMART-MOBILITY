# Benchmark trên workstation

CPU i5-12400F, RAM 16 GB, Python 3.12.15, SUMO 1.29.0; dùng CPU, runtime/lock hiện có. GPU RTX 3050 6 GB không tham gia pilot.

| Chỉ số 16 lượt độc lập | Kết quả |
|---|---:|
| Wall time mỗi run | 4,18–24,14 s |
| Wall time SUMO mỗi run | 4,08–5,71 s |
| SUMO RSS lớn nhất theo mẫu | 72.900.608 bytes |
| RAM host trống thấp nhất theo mẫu | 6.102.634.496 bytes |
| Payload mỗi run | 1.730.386–10.939.411 bytes |
| P95 tối ưu mỗi run, từ thấp đến cao | 0,03–451,41 ms |
| Số ứng viên trung bình mỗi run | 1,00–9,44 |
| Inference calls trong primary pilot | 0; D4 BLOCKED |

Microbenchmark riêng 60 query fixture cho P95 xác thực query khoảng 0,009 ms và P95 tối ưu khoảng 0,151 ms, cache có cả cold/warm. P95 của fixture không thay cho P95 V2. RSS và host memory lấy mẫu mỗi 10 bước, có thể bỏ qua đỉnh tức thời. Dữ liệu thô tại `run-kpis.csv` và `work/verification/microbenchmark.json`.
