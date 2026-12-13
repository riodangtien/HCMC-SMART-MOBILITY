# S1-A điều khiển Actuated

Mỗi 5 giây, tính nhu cầu theo làn vào, gộp theo pha. Với mỗi làn, dùng max(halting, E2 jam) + 0,20 min(count, 6) + 0,01 min(waiting, 120). Nhân với phần downstream còn trống tính từ occupancy trung bình của các làn nhận. Điều chỉnh target xanh bằng 39 + 3 × (điểm pha hiện tại trừ pha kế tiếp), làm tròn và kẹp 24–48 s qua Gate. Các pha và movement trong mỗi pha giữ theo đăng ký.

Điều khiển dựa trên ngưỡng và đo hiện tại. Service gap bị chặn trong mọi hướng, và báo riêng waiting/halting từng hướng để thấy đánh đổi. Hệ thống thiếu detector bắt buộc trở về lịch mặc định. [FHWA chương actuated timing](https://ops.fhwa.dot.gov/publications/fhwahop08024/chapter5.htm) · [So sánh](S0_S1_COMPARISON.md)
