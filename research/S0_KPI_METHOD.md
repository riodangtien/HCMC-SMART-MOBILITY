# Phương pháp KPI S0 tổng hợp

Thời điểm cắt là mẫu cuối cùng từ TraCI. Cohort giữ toàn bộ xe trong XML demand, kể cả xe không có dòng tripinfo. `completed` yêu cầu depart và arrival hợp lệ. Nếu xe không đến đích, duration thành công để trống và xe vẫn xuất hiện trong mẫu số hoàn thành. Giá trị âm từ SUMO là thiếu dữ liệu, trừ trạng thái được giải mã riêng. Bộ kiểm thử kiểm tra công thức trên dữ liệu biết trước và đầu ra ba định dạng.

| KPI | Công thức và nguồn | Đơn vị và giới hạn |
|---|---|---|
| Mean, median, P95 time | Mean/median/phân vị tuyến tính 95 của tripinfo.duration trên chuyến hoàn thành | s; luôn đọc cùng tỷ lệ hoàn thành |
| Tốc độ lưu thông | Tổng `speed × sampledSeconds` / tổng exposure hợp lệ trên cạnh thường | m/s; tránh trung bình không trọng số qua cạnh có ít xe |
| Thời gian chờ ở vùng nút | Tổng E2 `intervalHaltingDurationSum` theo detector/làn và cửa sổ 60 s | xe·s; đo đoạn phủ tối đa 60 m, không đại diện toàn bộ tiếp cận |
| Tổng timeLoss | Tổng tripinfo.timeLoss hợp lệ, gồm phần đã tích lũy của xe đã khởi hành nhưng chưa hoàn thành | xe·s; không quy 0 cho xe chưa khởi hành |
| Chiều dài hàng chờ | Max E2 `maxJamLengthInMeters` theo làn và cửa sổ, báo max mạng là max của các detector | m; bị chặn bởi vùng detector, không cộng ngang các làn |
| Mật độ | SUMO edgeData.density theo cạnh và phút, chỉ số mạng là trung bình cạnh-phút hoạt động | xe/km; không phải trung bình áp trọng số đường hay mật độ quan trắc |
| Lưu lượng theo nút | Tổng edgeData.left ở các cạnh thường nhập vào nút, theo cửa sổ và node ID | lượt/interval; proxy lúc hết cạnh. Dừng hành trình trong cạnh không được coi là lưu lượng qua nút. |
| Tỷ lệ hoàn thành | arriving trip / toàn bộ scheduled | 0–1; tổng hợp cả mạng và theo loại xe |
| Chưa hoàn thành | scheduled − completed. Tách chưa khởi hành khi depart thiếu hoặc âm | chuyến |
| Teleport và bất thường | Số lượt bắt đầu teleport TraCI và số ID liên quan va chạm tại mỗi bước | lượt/xe liên quan; không đồng nhất với số sự cố duy nhất |
| TTI | T / T tự do | N/A: thiếu chuẩn độc lập theo cohort/time window, xuất null |
| BTI | (P95 − mean)/mean trên chuyến hoàn thành; null khi mean không dương | tỷ lệ |
| Lưu lượng/năng lực | Lưu lượng / năng lực | N/A: chưa có năng lực đường hiệu chỉnh, xuất null. Bản đồ cờ phân tích không phải V/C. |
| Thời gian theo loại xe | Mean/median/P95 và mẫu số hoàn thành cho mỗi class | s; nhóm ít xe không đủ để kết luận thống kê |

Bổ sung chỉ số bình quân cận dưới thời gian hệ thống cho toàn bộ cohort. Xe chưa hoàn thành dùng max(0, thời điểm cắt trừ giờ dự kiến), xe đã hoàn thành dùng arrival trừ giờ dự kiến. Với run kết thúc theo giới hạn thông thường, báo thời gian cắt và số chưa hoàn thành. Lỗi socket/wall budget vẫn là failed và không sinh KPI thành công.

[SUMO TripInfo](https://eclipse.dev/sumo/docs/Simulation/Output/TripInfo.html). [EdgeData](https://eclipse.dev/sumo/docs/Simulation/Output/Lane-_or_Edge-based_Traffic_Measures.html). [E2](https://eclipse.dev/sumo/docs/Simulation/Output/Lanearea_Detectors_(E2).html).
