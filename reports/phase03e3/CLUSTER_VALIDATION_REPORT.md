# Đánh giá phân cụm

| Tập | Evaluation | k | Silhouette ↑ | DB ↓ | CH ↑ |
|---|---:|---:|---:|---:|---:|
| A | 720 | 8 | 0,595 | 0,700 | 711,49 |
| B | 28 | 3 | 0,226 | 1,231 | 10,25 |
| C shape | 100 | 2 | 0,368 | 1,053 | 58,15 |
| C magnitude | 100 | 2 | 0,530 | 0,930 | 54,89 |

Nghiệm thu dùng chia toàn run, tiền xử lý train-only, chọn k trên validation và báo cáo evaluation theo từng run. Điểm gộp B/C dùng profile trung bình qua hai run evaluation; kích thước đơn vị trong bảng là số thực thể, không nhân đôi. Metric bất định khi chỉ có một nhãn hoặc không đủ hỗ trợ; pipeline ghi rõ và từ chối fit suy biến. Cụm nhỏ tối thiểu ba thực thể và 2% trong lựa chọn tự động.

Chín dataset/registry/panel và scientific artifact của bốn fits tái lập checksum ở lần rebuild. Tập evaluation là độc lập theo seed nguồn 03E.2 và cùng thiết kế scenario. Cần holdout mạng hoặc scenario khác để tuyên bố transfer. Các số minh họa trong báo cáo gốc không dùng làm target tối ưu.
