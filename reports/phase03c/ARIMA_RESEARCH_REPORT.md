# ARIMA tham chiếu theo cạnh

Box và Jenkins hệ thống hóa mô hình tích phân tự hồi quy trong *Time Series Analysis: Forecasting and Control* (1970). Tham khảo công thức và chẩn đoán trong Hyndman và Athanasopoulos (2021). [Forecasting Principles and Practice, chương ARIMA](https://otexts.com/fpp3/arima.html)

Biến thể ARIMA(1,1,0) dùng sai phân một phút và hồi quy có drift. Với ∆y_t = y_t − y_(t−1), ước lượng ∆y_t = c + φ∆y_(t−1) + ε_t bằng bình phương tối thiểu có điều kiện. Fit theo cạnh trên các bộ ba liên tiếp trong từng run, gom các cặp sai phân hợp lệ qua run với cùng tham số cạnh. φ giới hạn trong [−0,95; 0,95], drift đánh giá lại theo φ đó. Suy diễn bằng lặp phương trình tối đa 15 bước, tích lũy về tốc độ và chặn dưới 0. Gốc cần bốn phút liên tiếp có tốc độ.

41/64 cạnh fit được, 23 thiếu điều kiện tối thiểu 40 cặp hoặc hạng 2. Conditional LS không có vòng tối ưu lặp cần hội tụ. Test H5/H15 có 4.555/3.074 khóa, MAE 5,309/5,560 km/h. Fit CPU 0,019 s, dự báo batch 16 gốc × 64 cạnh khoảng 2,446 ms, artifact 8.619 B. So sánh ARIMA dễ giải thích và nhẹ, nhưng ngoại suy đơn biến dễ sai khi nhu cầu thay đổi. Mã viết trong repo, gọi NumPy BSD-3-Clause, không lấy implementation đáng ngờ. [Giấy phép NumPy](https://numpy.org/doc/stable/license.html)
