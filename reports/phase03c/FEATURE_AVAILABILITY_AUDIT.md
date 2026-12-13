# Tính khả dụng của feature tại gốc dự báo

| Feature | Nguồn và giới hạn tại thời điểm t | Xử lý thiếu |
|---|---|---|
| `speed_mps`, `density_veh_km`, `entered_veh`, `left_veh`, `waiting_vehicle_s`, `vehicle_count_mean` | Tổng hợp edge của khoảng vừa đóng. Ánh xạ đến thiết bị/API hiện trường còn cần kiểm chứng. | Tốc độ thiếu thì UNKNOWN, giá trị 0 hợp lệ. Dữ liệu tùy chọn thiếu lưu null. |
| `speed_lag_1/2/3`, `speed_roll_mean/std/count` | Lag đúng phút trong cùng run/edge. Rolling trên t, t−1, t−2, t−3. | Lỗ khuyết giữ null, count phản ánh số quan sát. |
| `incoming_speed`, `outgoing_speed`, `spatial_speed`, ba `*_sample_count` | Tốc độ cạnh lân cận đã đóng cùng t, graph đúng phiên bản. | Mean null nếu không có mẫu, count 0. |
| `green_fraction` | Ảnh chụp pha vừa tới gốc t trong cùng run. | Null nếu thiếu snapshot chính xác, dữ liệu hiện trường chưa xác minh. |
| `congestion_indicator` | Tốc độ hiện tại dưới 50% giới hạn. | Null khi không biết tốc độ. |
| `length_m`, `speed_limit_mps`, `lane_count`, `in_degree`, `out_degree`, `direction_sin`, `direction_cos` | Thuộc tính graph tĩnh có hash. | Thiếu trường graph ở engine kích hoạt Persistence khi có tốc độ. |
| `edge_id`, đồng hồ địa phương ở t | Historical Median dùng bucket 15 phút và ID. Trong SUMO đồng hồ giả lập đi từ giờ neo theo profile, nên carry proxy thời đoạn. | Median fallback theo cạnh rồi median train toàn cục; đánh giá chỉ trên khóa quan sát. |
| Tổng nhu cầu, profile và mã one-hot, sine/cosine đồng hồ giả lập, seed, run ID, metadata phiên bản | Giữ cho lineage hoặc phân nhóm; loại khỏi bộ dự báo. | Engine từ chối trường feature không thuộc allowlist. |
| `target_mps`, `target_end_s`, dữ liệu tín hiệu và đối tượng sau t | Chỉ dùng làm nhãn hoặc đánh giá. | Nhãn đúng t+h, cùng run và edge, chỉ nhận phút có quan sát. |

Chuỗi neural dùng speed/density/left cùng mask. Chuẩn hóa train-only, mean mặc định được biểu diễn bằng 0 trong miền chuẩn hóa. Mỗi mẫu được cắt đến t, nhãn H5/H15 có mask riêng. Trình chia toàn run nên không có ranh giới chia giữa các phút trong cùng run. Nếu sau này chia trong run, embargo tối thiểu max horizon 900 s, và kiểm tra thêm vùng chồng lấp cửa sổ lịch sử. [Test](PHASE_03C_TEST_REPORT.md)
