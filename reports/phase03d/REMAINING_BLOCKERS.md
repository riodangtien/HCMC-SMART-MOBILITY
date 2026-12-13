# Giới hạn và điều kiện mở lại

| Giới hạn | Trạng thái / ảnh hưởng |
|---|---|
| Chỉ 1/52 controller được xác minh cho điều phối | BLOCKED cho cụm và mở rộng. Cần network có pha độc lập, liên kết đúng giao lộ, detector coverage và kiểm tra trajectory actual. |
| J1–J7, pha/time hiện trường, pedestrians | BLOCKED cho đại diện thực địa. Cần nguồn được duyệt, GVHD và audit vị trí. Ped clearance N/A trong fixture/pilot này. |
| Forecast chỉ có tốc độ ở một trong hai cạnh đích | Hạn chế observability. Penalty đóng góp đều hai pha, nên chưa có hiệu quả gia tăng. Cần độ phủ phân biệt các pha và preregistration mới. |
| Một seed mỗi case, profile/load lẫn nhau | BLOCKED cho suy luận thống kê hoặc hiệu ứng tải độc lập. Giữ chỉ số mô tả, không suy rộng. |
| Chiều 2.500 tăng thời gian toàn mạng dù có cải thiện P95 cục bộ | Kết quả bất lợi được giữ. Không retune từ pilot rồi coi là xác nhận độc lập. |
| Tải 5.000 và stress 10.000 | Chưa thử ở 03D, giới hạn pilot 2.500. Stress cũ giữ ngoài cohort. |
| Rẽ, saturation flow, storage, hành vi lane | Proxy, cần hiệu chỉnh. Không xác nhận fairness cho từng movement hoặc dữ liệu thật. |
| Điều phối cụm, S2/S3, ưu tiên và UI hoàn chỉnh | Ngoài phạm vi 03D. Chờ kế hoạch riêng. |
