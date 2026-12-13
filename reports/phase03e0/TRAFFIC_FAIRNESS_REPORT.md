# Công bằng giao thông và kết quả bất lợi

`fixture-fairness.csv` tách xe máy, ô tô, buýt và cấp cứu với số chuyến đầy đủ, chưa chèn, đang đi, mean/P95 chuyến hoàn thành, vehicle/person/weighted person-delay cận dưới. Đọc cùng `fixture-lanes.csv` (hướng trục và nhánh bên, ba nút) với queue bằng số xe dừng và quy đổi chiều dài theo 7,5 m/xe, `fixture-controller.csv` (độ trễ, spillback, đỏ tối đa) và `fixture-run-kpis.csv` (toàn mạng và từng profile/load/seed). Occupancy và trọng số thuộc fixture.

Fixed có thể giữ P95 tốt hơn pressure dù mean pressure cải thiện. Forecast-on so với off làm P95 xấu hơn bình quân 23,585 s và person-delay cận dưới cao hơn 2.536,87 person·s một lượt. Mẫu cấp cứu ít. Không đặt ngưỡng non-inferiority; chưa có căn cứ để quy lợi ích cho từng cá nhân hoặc bảo đảm ưu tiên. Báo cáo fairness hiển thị mẫu số theo nhóm và trạng thái censoring để tránh so sánh riêng tập hoàn thành khi tỷ lệ hoàn thành khác nhau.
