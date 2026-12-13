# Khả năng ảnh hưởng của dự báo đến tín hiệu

Phase 03D ghi 208 inference batch, 416 dự báo và 1.044 quyết định có hệ số forecast khác 0. Trong cả 5/5 cặp, thời lượng đề xuất, phê duyệt, trace đèn và KPI giống nhau. Hai pha được cấp các đích chung, nên khi trọng số lane cân bằng, thành phần dự báo chung triệt tiêu trong hiệu hai áp lực. `historical-forecast-movement.csv` phân rã theo lane vào/ra, edge đích, controlled link, pha thực, horizon, profile/tải và cửa sổ. Các dòng theo link có thể dùng chung edge, không cộng như dự báo độc lập.

Adapter fixture cho phép thông tin H5 chỉ khi **tất cả** movement của hai pha có đủ phút đóng, đúng thời gian sống, đủ ít nhất 15 vehicle-seconds mẫu, và độ tương phản đạt ngưỡng đăng ký 0,10. Cả đích dùng một baseline tốc độ giới hạn cạnh. Cạnh thiếu dữ liệu ghi unavailable và giá trị null. Khi thiếu hỗ trợ hoặc hai pha không khác đủ lớn, forecast-on dùng feedback như forecast-off. H15 chỉ đánh giá ngoại tuyến, không tham gia quyết định. HistGB giữ nguyên trên V2 và không chạy chéo graph.

| Tầng | Kết quả fixture độc lập |
|---|---:|
| Proposal có tương phản đủ ngưỡng | 5.857 |
| Target khác ở trạng thái feedback giống nhau | 43 |
| Thời lượng còn lại được duyệt khác ở cùng feedback | 36 |
| Giây-nút có đèn thực khác trong cửa sổ hai trace cùng tồn tại | 41.390 |
| Mean chênh forecast-on − forecast-off, 12 cặp | +3,746 s |

“Cùng feedback” so pha, đèn, tuổi pha và lane snapshot. Sau can thiệp, chuỗi trạng thái có thể phân kỳ. Số giây-nút khác đèn không phải số lần can thiệp độc lập. KPI người hoàn thành đọc cùng tỷ lệ hoàn thành và people-delay có censoring. Bảng `fixture-forecast-coverage.csv` giữ mẫu số coverage. Khả năng tạo ảnh hưởng đo được trên fixture. Không chuyển kết luận sang HistGB/V2.
