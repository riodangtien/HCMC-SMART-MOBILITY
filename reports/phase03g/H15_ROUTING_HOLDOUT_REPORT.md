# H15 routing holdout Văn Thánh V2

Ba seed 95311–95313, mỗi seed 120 chuyến chiều, cùng nhu cầu và tín hiệu native fixed, cutoff 4.500 giây. Kiểm chứng bốn arm R1 free-flow, R2 phút hiện tại, R3 H5 và R3 H15. Dự báo phải chạy trên registry đã pin, cùng phiên bản graph và phút đã chốt. Arm R3 đều giữ TTL, nhịp cập nhật, tỷ lệ tham gia/tuân thủ và guard 03E.1.

| Arm | Hoàn tất | Cập nhật dùng forecast | Áp dụng đổi tuyến | Person-delay cận dưới (person-s) |
|---|---:|---:|---:|---:|
| Free-flow | 360/360 | 0 | 0 | 52.181,35 |
| Hiện tại | 360/360 | 0 | 0 | 52.181,35 |
| H5 | 360/360 | 634 | 2 | 52.201,55 |
| H15 | 360/360 | 627 | 2 | 52.201,55 |

H5 và H15 cùng có 851/6.144 edge opportunities có forecast. Giao hỗ trợ có 627 truy vấn và 121 origin-edge. Cặp query được ghép vehicle, thời điểm, cạnh hiện tại và đích. Cặp edge so cùng edge/origin và nhãn t+h đúng horizon mỗi arm. KPI full cohort và cặp hỗ trợ trả lời hai câu hỏi khác nhau. Không có teleport hay va chạm ghi nhận trong 12 lượt. Generalized cost ở pilot gồm thời gian travel-only đã công bố. H15 chưa có bằng chứng cải thiện KPI. Truy vấn ETA lệch cực trị ở seed 95312 được giữ nguyên. `work/h15` và `work/routing-cost-sources.csv` có thời gian, delay, latency, hỗ trợ và fallback theo seed.
