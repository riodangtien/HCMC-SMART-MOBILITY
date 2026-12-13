# Giao thức và pilot đóng vòng

| Case | SUMO profile | Tải | Seed |
|---|---|---:|---:|
| Smoke | morning | 100 | 7101 |
| Thấp điểm | offpeak | 500 | 7102 |
| Sáng | morning | 1.000 | 7103 |
| Chiều | afternoon | 2.500 | 7104 |
| Mật độ cao | dense | 1.000 | 7105 |

Năm policy mỗi case: S0 fixed, S1-A actuated, S1-B pressure, S1-C forecast-off, S1-C forecast-on. Forecast-off dùng cùng controller/thiết lập pressure. Mỗi case cùng SHA-256 network, instrumented detectors, demand, routes, vehicle types và seed. Kết thúc tự nhiên hoặc cutoff 4.500 giây, cùng clear window trong giới hạn đó. Không loại warm-up. KPI toàn cohort dùng schedule khởi hành; chuyến chưa đến dùng thời gian đã trôi qua đến cutoff như cận dưới, tách completion và undeparted. Không loại lượt vì hiệu quả yếu. Seed đây khác các seed train/validation/final-holdout forecast.

Giao thức đăng ký trước khi chạy gồm smoke 100 chuyến với tất cả biến thể, completion ≥95%, va chạm 0, vi phạm 0 và decision p95 ≤120 ms. Sau fixture và smoke đạt, chạy tuần tự bốn case bổ sung. Phạm vi điều phối giữ một site duy nhất vì 51 site khác chưa đạt điều kiện, dù SUMO chạy toàn mạng. Cả 25 lượt đạt completion 100%. Hai teleports ở dense S0; giữ outcome bất lợi và phép đối chứng. Case 5.000 và stress 10.000 ở ngoài pilot. [KPI](S0_S1_COMPARISON.md)
