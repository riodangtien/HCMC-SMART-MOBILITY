# Kết quả phân loại t+5 phút

| Phương án | Accuracy cả từ chối | Macro F1 | Balanced accuracy | Độ phủ có nhãn | CONGESTED → CLEAR |
|---|---:|---:|---:|---:|---:|
| Đa số | 0,3890 | 0,1867 | 0,3333 | 0,9999 | 0 |
| Trạng thái hiện tại giữ nguyên | 0,8365 | 0,8381 | 0,8378 | 0,9999 | 817 |
| Logistic | 0,7523 | 0,8157 | 0,7639 | 0,8472 | 662 |
| Random forest | 0,7938 | 0,8479 | 0,8011 | 0,8754 | 600 |
| HistGB candidate | 0,8235 | 0,8590 | 0,8248 | 0,9190 | 641 |

18 run train, 7 validation, 5 holdout theo phân tách 03C. Giới hạn mẫu huấn luyện theo run và ngưỡng từ chối được đăng ký trước. Chọn HistGB theo macro F1 validation. Trên holdout, macro F1 cao hơn persistence nhưng accuracy và độ phủ thấp hơn. Kết quả 1,0 của quy tắc hiện tại trên nhãn tạo bằng chính quy tắc chỉ đo tính nhất quán. ECE top-label chưa hiệu chuẩn bằng 0,0116 trên dự đoán được trả lời. Độ tin cậy theo bin, ngữ cảnh, mẫu sai và thời gian chạy nằm trong `work/classification/`. Ứng dụng chỉ nhận nhãn quy tắc quan sát mô phỏng.
