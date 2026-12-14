# Kết quả pilot D0–D3

16/16 lượt độc lập hoàn tất, 8 fixture và 8 Văn Thánh V2. Mỗi mạng có hai seed và bốn arm ghép theo hash lịch gốc. Mọi chuyến thuộc 16 lượt đã đến đích trước cutoff, không có teleport hoặc collision involvement. Cột dưới là trung bình hai chênh lệch seed, giây mỗi chuyến trong toàn cohort.

| So với D0 | Fixture Δ thời gian từ giờ đã lên lịch | Fixture Δ chi phí tổng quát | V2 Δ thời gian | V2 Δ chi phí tổng quát |
|---|---:|---:|---:|---:|
| D1 chỉ đổi tuyến | −280,160 | −321,941 | +0,186 | +0,264 |
| D2 chỉ đổi giờ | −161,869 | −176,557 | 0,000 | 0,000 |
| D3 kết hợp | −305,157 | −344,832 | +0,186 | +0,264 |

Fixture D3 có 77 chuyến đổi giờ và 181 chuyến đổi tuyến qua hai seed. So riêng với D1, hiệu ứng thời gian thêm của D3 là khoảng −25,00 s/chuyến trên fixture. Kết quả gộp không quy toàn bộ cải thiện cho giờ xuất phát. Trên V2, D2 giữ giờ với toàn cohort do không đạt điều kiện gợi ý; D3 đổi tuyến một chuyến mỗi seed, không đổi giờ. D3 theo từng seed V2 có thay đổi chi phí tổng quát −0,033 và +0,561 giây, không cho thấy cải thiện nhất quán.

Đối chiếu `work/evaluation/paired.csv`, `run-kpis.csv` và `trip-metrics.csv`. Báo cả thời gian đi sau chèn, giờ đến so lịch gốc, penalty đổi giờ/đến trễ, và person-delay. Giá trị fixture là hiệu ứng của mô phỏng riêng đã đăng ký. Tập hai seed/mạng không đủ để suy hiệu ứng ngoài thử nghiệm hoặc kiểm H4 về điểm bão hòa.
