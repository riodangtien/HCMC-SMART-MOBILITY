# Đề xuất Phase 03D · điều khiển tín hiệu trong SUMO

**Trạng thái thiết kế, chờ phê duyệt riêng.** Phạm vi trước mắt gồm S0 fixed-time và thiết kế so sánh các controller cho mô phỏng có bảo vệ. Dự báo tốc độ sai số thấp chỉ là kết quả dự báo, lợi ích điều khiển phải đo bằng so sánh đóng vòng với kịch bản ghép seed có cổng chất lượng.

| Policy | Dữ liệu và hành động | Điều kiện thử tiếp |
|---|---|---|
| Fixed-time | Chương trình gốc, các pha và duration cấu hình | Benchmark S0 và chương trình fallback |
| Actuated | Đầu dò/queue, gọi và kéo dài pha trong tập hợp hợp lệ | Kiểm detector availability và hiệu chỉnh min/max green |
| Max pressure | Queue vào/ra, turning ratios, discharge và sức chứa downstream. Chọn pha với pressure tổng lớn nhất trong tập hợp được phép | Thử công bằng, tránh starvation và spillback |
| Forecast-assisted | Dùng tốc độ dự báo và coverage kèm các proxy queue quan sát. Điều chỉnh thứ tự/extend pha theo biên độ giới hạn | Đo so với cùng policy forecast-off, đánh giá khi thiếu dữ liệu và lỗi |
| RL | Observation/action cùng safety gate, reward cảnh báo delay và fairness | Tham khảo sau khi có baseline mạnh, nhiều seed, ngân sách và nghiệm thu an toàn |

Interface thiết kế `observe(timestamp, graph_version, program_state, queue_by_movement, occupancy, elapsed_green, pedestrian_request, data_quality)` → `propose(state, forecast=None)` → `validate(action, state)` → `apply_in_simulation(safe_action)`. State gồm sensor timestamp, độ phủ, queue/occupancy downstream, pha hiện tại, elapsed và hàng chờ ưu tiên/crossing chỉ nếu đã mô hình hóa. Action gồm hold hoặc request next valid phase/extension. State machine độc lập của safety gate quản lý green → yellow → all-red → pha được phép; lưu lỗi và lý do.

Ràng buộc min/max green theo điểm giao, yellow và all-red theo cấu hình đã thẩm định, conflict matrix từng movement/phase, giới hạn thời gian chờ và pedestrian clearance khi mô hình hóa. Ràng buộc tách khỏi mục tiêu. Dữ liệu quá hạn, lỗi graph, conflict hoặc controller lỗi thì quay về chương trình mặc định qua chuyển pha an toàn. Ưu tiên tái hiện logic trong smoke fixture trước khi thử S1. Đánh giá safety violations, delay/travel time, throughput, P95 queue/wait, starvation, spillback, fairness, tần suất fallback và thời gian tính. Chốt paired seeds, profile/tải, cutoff và tiêu chí dừng trước thử nghiệm. Thiết kế chờ chốt vùng, sensor, conflict matrix và điều kiện nghiệm thu.

[SUMO traffic lights](https://sumo.dlr.de/docs/Simulation/Traffic_Lights.html) · [Varaiya, Max pressure control of a network of signalized intersections](https://doi.org/10.1016/j.trc.2013.08.014)
