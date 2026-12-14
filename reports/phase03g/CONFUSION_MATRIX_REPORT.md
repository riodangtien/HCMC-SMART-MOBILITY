# Ma trận nhầm lẫn t+5 phút

Hàng là nhãn tương lai trên holdout, cột là dự đoán. UNKNOWN gồm dự đoán bị từ chối hoặc dữ liệu không đủ. Các dòng không có nhãn tương lai được ghi trong mẫu số độ phủ tổng, không dùng để tính confusion matrix.

| HistGB | CLEAR | SLOW | CONGESTED | UNKNOWN | Tổng |
|---|---:|---:|---:|---:|---:|
| CLEAR | 42.096 | 1.928 | 138 | 2.851 | 47.013 |
| SLOW | 3.436 | 43.756 | 3.283 | 5.373 | 55.848 |
| CONGESTED | 641 | 4.273 | 32.373 | 3.408 | 40.695 |

641/40.695 trường hợp ùn tắc bị báo thông thoáng, khoảng 1,58%. Giữ loại lỗi này trong báo cáo từng profile và độ khó, cùng coverage/missingness. `work/classification` có bảng raw, chuẩn hóa hàng cho cả năm phương án, precision/recall/F1 từng lớp, reliability và ví dụ theo seed/edge/time. Nếu chuyển thành quyết định tuyến hoặc cảnh báo, cần dữ liệu độc lập xác nhận ngưỡng và chi phí lỗi.
