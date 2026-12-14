# Thời gian trễ theo người và xe

Dùng free-flow tuyến gốc theo từng loại xe, so chung theo chuyến. Delay d = max(0, arrival/cutoff − lịch đã áp dụng − free-flow). Vehicle-delay Σd, person-delay Σnᵢdᵢ, weighted Σnᵢwᵢdᵢ chỉ báo sensitivity với bus 1,25 và cứu thương 1,5. Dời giờ và route không đổi ID/type/OD. Cost tổng quát riêng gồm delay và phạt dời giờ, không tính phí người thật. Row có actual departure, arrival, cutoff, occupancy, travel completed, planned elapsed và lower bound. Failed run dùng thời điểm quan sát cuối và không được đưa vào delta exact chính.

| Seed | S0 | S1 | S2 | S3 |
|---|---:|---:|---:|---:|
| 94201 | 101.627,37 | 75.195,37 | 67.827,37 | 67.827,37 |
| 94202 | 102.991,75 | 70.950,75 | 67.993,75 | 72.029,75 |
| 94203 | 89.055,72 | 68.875,72 | 65.025,72 | 63.115,72 |

Đơn vị người-giây, occupancy synthetic. Completion, throughput, queue, speed proxy, P95 và starvation/spillback báo thêm trong scientific-summary và network-series. Đơn vị aggregate không hoán đổi cho nhau.
