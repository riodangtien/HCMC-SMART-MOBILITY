# Phân tích thống kê ghép cặp

Đơn vị lặp là run SUMO có seed và nhu cầu độc lập. Tính MAE mỗi run trên khóa trùng, lấy hiệu từng mô hình với Persistence và HistGB, sau đó trình bày delta theo run. Các cạnh/phút phụ thuộc không gian và thời gian. Mẫu số cho phép mô tả trong các profile được chọn, không đại diện hiện trường. Trong ba profile khác offpeak chỉ có một run ở holdout mỗi profile.

Bootstrap mô tả 4.000 lần theo cluster run, seed 381, trọng số đều theo run. Theo Persistence, delta trung bình của STGCN H5 là −1,230 km/h, khoảng percentile [−1,657; −0,801] với 5 run. H15 −0,617 [−0,853; −0,415] với 4 run. HistGB H15 −0,086 [−0,395; +0,172]. Khoảng nhạy với thành phần run; dùng mô tả, không phán quyết ý nghĩa thống kê. H15 dense không nằm trong cohort tám mô hình.

Kiểm tra nhạy seed validation. LSTM ở seed 382 có MAE 4,654/4,915 km/h so với 4,722/5,049 của seed 381. STGCN 4,805/4,975 so với 4,695/4,885. RF đổi MAE ~+0,00003/−0,0030 km/h và HistGB +0,00083/−0,00833 trên toàn mạng. Sai khác từng khóa tối đa có thể >2 m/s dù MAE tổng thể ổn định. ARIMA, Ridge, Persistence và median dùng quy trình định trước không tham số seed ngẫu nhiên. [Bằng chứng](EVIDENCE_INDEX.md)
