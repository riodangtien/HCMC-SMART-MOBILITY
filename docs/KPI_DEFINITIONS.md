# Định nghĩa KPI

| Chỉ số | Tính toán và điều kiện |
|---|---|
| Chuyến hoàn thành | Đếm arrival hợp lệ trong cửa sổ. Ghi riêng scheduled, unfinished, depart delay và teleport khi có. |
| Thời gian hành trình (s) | Thời gian chạy từ xuất phát đến đến đích; ghi rõ xử lý dời giờ và chờ trước khởi hành. |
| Thời gian giảm (%) | 100 × (T0 − Ts) / T0 trên cặp tương ứng, T0 > 0. |
| Tốc độ mạng | Tổng vehicle-km / tổng vehicle-hour trong cùng vùng và thời gian. |
| TTI, BTI | T/T_freeflow; (P95 − trung bình)/trung bình trên cùng cohort, ghi nguồn T_freeflow. |
| Person-delay | Tổng số người × trễ theo chuyến. Lưu giả định số người và nhóm ưu tiên. |
| Hàng chờ, CO₂ | Ghi định nghĩa ngưỡng/tổng hợp và mô hình phát thải. Chưa công bố CO₂ nếu thiếu căn cứ. |
| UX | Tỷ lệ hiểu đúng, hoàn thành, trung vị thời gian, yêu thích Likert. SUS = 2,5 × tổng điểm quy đổi lẻ x−1/chẵn 5−x. |

Fixture Phase 01 hiện ghi `mean_duration_s`, `total_time_loss_s`, `total_waiting_s` và số chuyến. Các trường đọc từ tripinfo, chỉ tổng hợp chuyến hoàn thành. Chỉ số trễ SUMO và phép đo UX mang ý nghĩa khác nhau. [SUMO TripInfo](https://eclipse.dev/sumo/docs/Simulation/Output/TripInfo.html). [ĐC/KB/LR](REFERENCES.md).
