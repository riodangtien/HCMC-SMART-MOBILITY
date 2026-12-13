# Quyết định mô hình cho engine CPU

HistGB được chọn bằng validation chỉ trên toàn mạng trước khi chấm holdout. Cần đủ phủ khóa có speed và labels, MAE trung bình H5/H15 cải thiện ít nhất 0,10 km/h để thay ứng viên HistGB, MAE ùn tắc chênh không quá +0,25 km/h so với ứng viên, latency tối đa 20 ms/512 hàng CPU. Khi HistGB không qua cổng, chọn ứng viên có MAE thấp nhất trong cohort hợp lệ. HistGB H5/H15 validation MAE 3,969/4,616 km/h, RF 3,962/4,596, cải thiện trung bình khoảng 0,013 km/h. HistGB latency 1,822/1,603 ms, độ phủ cả hai horizon tương đương các baseline toàn mạng.

Registry khóa kèm model, data, graph, manifest và dự báo validation. LSTM/STGCN có tín hiệu tốt trong nghiên cứu subgraph nhưng điều kiện phủ toàn mạng chưa có. ARIMA không fit ở 23/64 cạnh trong subgraph. Giữ các mô hình này ở workflow đánh giá offline. Persistence trả tốc độ gốc hợp lệ khi model chính lỗi hoặc thiếu thuộc tính bắt buộc. [Engine](FORECASTING_ENGINE_REPORT.md)
