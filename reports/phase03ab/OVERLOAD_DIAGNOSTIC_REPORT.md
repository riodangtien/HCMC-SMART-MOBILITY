# Chẩn đoán quá tải S0

**SIMULATED · Văn Thánh PROVISIONAL.** Đọc bằng chứng Phase 02 ở chế độ chỉ đọc. Mạng so sánh có 1.016 nút, 1.942 cạnh, 52 bộ điều khiển tín hiệu và 77 detector E2. Bảy điểm J1–J7 và năm trục giữ nguyên trong metadata.

| Lượt | Giờ cắt (s) | Hoàn thành | Chưa hoàn thành | Chưa xuất phát | Teleport | Tốc độ (km/h) | Wall (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Phase 02, 5.000 | 4.202 | 5.000 | 0 | 0 | 34 | 21,02 | 18,51 |
| Phase 02, 10.000 đối chứng | 4.500 | 6.045 | 3.955 | 1.681 | 410 | 5,85 | 53,68 |
| Phase 03, 10.000 xả tải dài | 6.300 | 7.667 | 2.333 | 835 | 617 | 4,76 | 76,49 |

Đầu vào 10.000 có cùng network, lịch demand, cấu hình xe/tín hiệu, seed 42 và ngưỡng teleport 300 s. Đổi duy nhất giờ cắt 4.500 → 6.300 s, tạo run ID mới. Thêm 1.622 lượt hoàn thành và giảm 846 xe chưa xuất phát, nhưng tăng 207 lượt teleport. Đây là thay đổi cửa sổ quan sát, không phải cải thiện năng lực. Không tắt teleport để tránh gộp lại thêm một yếu tố. Thử thay đổi ngưỡng teleport có thể là nghiên cứu độ nhạy riêng trong tương lai. [SUMO về teleport](https://eclipse.dev/sumo/docs/Simulation/Why_Vehicles_are_teleporting.html).

- **Nút thắt không gian.** Ở 10.000, các cạnh Xô Viết Nghệ Tĩnh `599650678#13`, `1173855538#0` và `1173855538#1` có 22, 18, 16 lượt teleport. Đếm nguyên nhân ghi trong `sumo-errors.log` là 285 chờ ùn, 121 nhường, 4 sai làn. Hàng chờ cao nhất 55,04 m ở `1267913083#0_1`, nút `14249465717`. Detector chỉ thấy vùng gần nút.
- **Liên hệ lan truyền.** Cờ cạnh chậm dùng tốc độ dưới 50% giới hạn và phơi nhiễm tối thiểu 30 xe·giây. Đỉnh cạnh chậm đồng thời là 251 ở 10.000, 82 ở 5.000. Có 280/1.210 lượt cạnh mới chậm nối trực tiếp phía sau cạnh chậm phút trước tại 10.000, so với 102/731 tại 5.000. Đây là tín hiệu liên hệ theo topology, chưa chứng minh chiều nhân quả hoặc loại trừ nhu cầu chung.
- **Nhập mạng và OD.** 10.000 chuyến chia theo bốn phần giờ phát sinh là 994/3.039/4.009/1.958. Khi cắt ở 4.500 s, bốn nhóm chèn được 994/3.009/3.184/1.132. P95 chậm xuất phát của xe đã vào tăng từ 2,75 s ở 5.000 lên 1.526,92 s ở 10.000. Pool có tối đa 30 tuyến mỗi loại xe với bias về ga. Mô hình này có thể gom quá nhiều xe vào các cạnh nhập nhất định. Nhóm xe chưa xuất phát còn bị kiểm duyệt theo thời điểm cắt.
- **Mạng và hành vi.** Phase 02 kiểm tra ma trận xung đột xanh bảo vệ, quyền hướng, cấu trúc mạng và các guard rẽ. Program đèn tĩnh là mặc định nhập, không có số đo pha/chu kỳ. Đội xe nhiều xe máy với giả định lane-based và không có hiệu chỉnh chen làn. Không quy toàn bộ thất bại cho lỗi mạng hoặc cho xe máy. Tách các phép đo về pha, kết nối, nhu cầu và phủ OD trước khi hiệu chỉnh.
- **Tài nguyên.** 10.000 đối chứng còn khoảng 3,86 GiB RAM khả dụng ở điểm thấp nhất và RSS SUMO lấy mẫu khoảng 110,9 MiB. Lượt 6.300 s cũng không dừng do cổng tài nguyên. Chứng cứ hỗ trợ giải thích bởi nhu cầu/điểm nhập/cửa sổ quan sát của mô hình, chưa đo năng lực thực tế.

Dữ liệu của 10.000 và chẩn đoán được giữ ngoài tập fit/test chính. Kịch bản test chiều 5.000 bị loại theo cổng trước huấn luyện, không dùng để lựa chọn mô hình.
