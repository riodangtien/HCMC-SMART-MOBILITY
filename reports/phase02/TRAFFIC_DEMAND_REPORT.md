# Nhu cầu giao thông tổng hợp

Nguồn `synthetic`. S0 dùng PCG64 của NumPy, một seed cho lựa chọn pool OD, giờ và loại xe. Bắt đầu/kết thúc tại những cạnh đủ dài và được class phép, ưu tiên trục có tên trong khu vực. Tạo tối đa 30 tuyến hợp lệ cho mỗi class; giữ tuyến 400–3.500 m, kiểm từng movement và bộ chặn rẽ từ bản đồ. OD hướng ga hoặc đi xa ga được lọc theo chênh lệch khoảng cách đến mốc Văn Thánh. Ra đường thật cần ma trận OD và kiểm đếm độc lập.

| Profile | Cửa sổ sinh | Trọng số bốn phần thời gian | Hướng OD giả định | Số xe theo bốn phần khi sinh 100 chuyến seed 42 |
|---|---:|---|---|---|
| `offpeak` | 3.600 s | 1, 1, 1, 1 | cân bằng | 27, 22, 25, 26 |
| `morning` | 3.600 s | 1, 3, 4, 2 | gần ga hơn | 10, 24, 41, 25 |
| `afternoon` | 3.600 s | 1, 2, 4, 3 | xa ga hơn | 11, 14, 39, 36 |
| `dense` | 1.800 s | 1, 3, 3, 1 | cân bằng | 12, 37, 41, 10 |

Tỷ lệ đầu vào 75% xe máy, 22% ô tô, 2,5% xe buýt, 0,5% cấp cứu là giả định kiểm thử. Sai khác làm tròn bảo đảm mỗi loại có ít nhất một chuyến. Với 100 chuyến phân bổ 75/22/2/1. S0 benchmark sử dụng profile morning. Ba profile còn lại đã có đầu ra sinh và route hợp lệ cho 100 chuyến; chưa benchmark riêng. Tệp `demand.json` và `demand.rou.xml` ghi lịch, class, seed, số chuyến, pool, tỷ lệ theo thời gian, dwell và hash.
