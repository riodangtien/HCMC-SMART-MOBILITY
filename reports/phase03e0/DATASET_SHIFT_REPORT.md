# Dịch chuyển phân phối S0 → S1

Ghép lịch sử trong từng case/seed, theo edge và thời điểm đóng phút, hoặc lane cho queue. Giữ outer union để báo thiếu ở từng arm, chỉ tính Wasserstein 1 trên cặp cùng có quan sát và báo median delta. Đọc riêng tốc độ, mật độ, số xe đi vào, waiting, queue và halt-vehicle-seconds. Các edge/phút chịu tự tương quan theo thời gian và không gian, vì vậy báo mô tả, không gán p-value từ số hàng. Phút không có xe và lỗi cảm biến đều có thể gây thiếu, không chuyển thành 0.

Ví dụ afternoon 7104 S0/forecast-on có 35.390 ô edge/phút hợp. Tốc độ quan sát 34.184 S0, 34.251 S1, ghép được 33.048; Wasserstein 0,030 m/s. Mật độ 0,620 veh/km, entered 0,047 veh/phút. Queue có 5.698 ô lane/phút, ghép 5.467, Wasserstein 0,052 m. Sai khác toàn mạng nhỏ theo mẫu ghép có thể cùng tồn tại với chênh lệch lớn trên một số edge. CSV có phân rã theo từng policy và profile.

**S1 fixture độc lập.** Persistence trên cửa sổ đóng và cùng movement/timestamp có label ở cả S0/S1. H5 có 1.807 ô ghép, MAE S0 0,531 m/s và S1 0,614 m/s. H15 có 1.091 ô, lần lượt 0,680 và 0,868 m/s. Bảng accuracy giữ profile, load, site, movement và horizon. Đây là kết quả trên mô hình persistence tổng hợp.

**S1 Văn Thánh V2 mới tại một nút.** Bốn lượt hoàn thành, không có vi phạm đèn thực. Trên các label hợp lệ từ hai lượt S1 seed 83221/83222, HistGB H5 1,885 km/h với 107 mẫu, persistence 2,301 km/h; H15 2,055 km/h với 90 mẫu, persistence 2,474 km/h. Số mẫu có phụ thuộc và bị lọc bởi support/availability, không xác nhận tổng quát toàn mạng. `v2-holdout-r1/s1-movement-accuracy.csv` giữ mẫu số và sai số theo movement/horizon/tải; pin registry và nhu cầu ghép được ghi trong manifest.

Không huấn luyện lại. Khi có dữ liệu mới, chỉ xem xét refit sau khi đăng ký split theo run/seed độc lập, diện phủ theo movement, kiểm tra drift profile/load và so sánh persistence trên tập khóa.
