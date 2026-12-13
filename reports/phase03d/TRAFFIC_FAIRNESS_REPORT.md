# Công bằng theo hướng và nhóm phương tiện

P95 dưới đây là phân vị trên các ảnh chụp 5 giây của mean waiting time trên các làn có xe. Queue là đếm đang dừng, phân phối theo mẫu lane và gộp theo cạnh vào. Một lane có nhiều hướng rẽ được đếm một lần. Dữ liệu theo hướng rẽ cụ thể chưa xác minh.

| Chiều, seed 7104 | S0 | Actuated | Pressure/forecast-on |
|---|---:|---:|---:|
| Hướng `1508462064` P95 wait proxy (s) | 37,602 | 24,000 | 25,000 |
| Hướng `525277407` P95 wait proxy (s) | 42,000 | 34,000 | 32,271 |
| Hướng `525277407` mean queue (xe) | 0,558 | 0,603 | 0,617 |
| Toàn mạng mean waiting của xe đã vào mô phỏng (s) | 50,288 | 65,552 | 63,919 |

Các cải thiện P95 cục bộ đi cùng tăng queue trung bình trên một hướng và tăng wait toàn mạng. Đây là đánh đổi theo phạm vi đo. Không có event theo proxy starvation/wait mean và occupancy≥70% trong các samples pilot. Gate vẫn từ chối 134 đề xuất điều chỉnh theo ngưỡng bảo thủ về downstream. Red-service gap tối đa trong pilot 53 s, thấp hơn trần 60 s của mô hình. Red-service gap và proxy wait không xác nhận mọi xe đều không bị starvation.

`by-vehicle.csv` giữ scheduled/completed, cận dưới thời gian, mean và P95 wait theo motorcycle, car, bus và ambulance khi có xe. Các nhóm nhỏ là thống kê mô tả. S1 không gắn ưu tiên theo loại xe. [So sánh toàn mạng](S0_S1_COMPARISON.md)
