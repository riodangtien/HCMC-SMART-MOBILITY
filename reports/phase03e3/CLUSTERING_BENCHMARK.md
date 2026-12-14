# Benchmark CPU

| Fit | Fit và stability (s) | Peak RSS mẫu, MiB | Gán cả evaluation (ms) | Artifact (byte) |
|---|---:|---:|---:|---:|
| A | 0,952 | 191,70 | 0,0689 | 222.073 |
| B | 0,400 | 189,28 | 0,0041 | 35.590 |
| C shape | 0,352 | 189,58 | 0,0055 | 51.393 |
| C magnitude | 0,309 | 189,61 | 0,0052 | 50.911 |

Feature engineering 4,736 giây và sinh hình nghiệm thu 4,573 giây. Python 3.12.15, Windows trên Intel Core i5-12400F/16 GB. Tác vụ chạy CPU, threading nội bộ giới hạn hai. RSS gồm interpreter và thư viện. Latency chỉ tính phép gán tâm trong bộ nhớ, chưa tính IO hay API. K-means/Ward hỗ trợ các cohort hiện tại với headroom. Ward có bộ nhớ khoảng cách tăng bậc hai, giới hạn 3.000 hàng và ưu tiên profile aggregate. Không fit Ward trên panel 888.110 hàng. Số gốc trong `benchmark.json`, `build-summary.json` và `visualization-benchmark.json`.
