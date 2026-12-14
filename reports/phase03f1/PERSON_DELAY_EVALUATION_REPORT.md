# Đánh giá person-delay trên dữ liệu mô phỏng đã phát hành

d = max(0, (arrival hoặc cutoff chung) − giờ đi đã lên lịch − free-flow tuyến gốc D0). Phần trước khi xe vào mạng vẫn thuộc thời gian từ lịch đã áp dụng. D0 original-route free-flow giữ chung theo chuyến so được, kể cả khi S2 đổi tuyến. So này phản ánh trễ so với cùng chuẩn, không phải `timeLoss` của SUMO. Vehicle-delay = Σd, person-delay = Σnᵢdᵢ, weighted = Σnᵢwᵢdᵢ chỉ dùng sensitivity. Occ low/base/high khóa trước. Bus 10/20/40, xe máy 1/1/2, car 1/2/3, ambulance 2/2/4 người. Weighted sensitivity base giữ bus 1,25 và ambulance 1,5, chưa được duyệt policy.

S0 native-fixed D0, S1 single-site D0, S2 single-site D3. Ghép seed 86121 trong từng mạng, chính xác hash original demand/network và các thuộc tính cohort. Đọc lại sáu manifest v4, không chạy SUMO mới. Kết quả occupant base, đơn vị người-giây.

| Mạng | Chuyến mỗi arm | S0 | S1 | S2 |
|---|---:|---:|---:|---:|
| Departure fixture | 360 | 415.827,23 | 125.603,71 | 69.269,13 |
| Văn Thánh V2 provisional | 180 | 25.757,19 | 25.667,19 | 25.830,19 |

Cả sáu lượt hoàn thành. Nếu chưa đến, báo lower bound và completion trên toàn scheduled; exact paired delta chỉ dùng chuyến hoàn thành cả hai. Nếu occupancy thiếu, giữ coverage và thiếu person-delay tổng trên mẫu không đầy đủ. Thống kê theo loại xe, lịch cố định và opt-in S2. Tổng generalized cost kế thừa chỉ so cặp hoàn thành và ghi riêng, đơn vị giây tương đương. Kết quả là baseline mô phỏng, không có can thiệp CMS. [SUMO TripInfo](https://eclipse.dev/sumo/docs/Simulation/Output/TripInfo.html)
