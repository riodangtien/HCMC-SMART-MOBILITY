# Unity Digital Twin

| Mode | Nguồn có thẩm quyền | Contract | Giới hạn |
|---|---|---|---|
| Mirror | SUMO confirmed frames hoặc replay ghi nhận | Run ID, graph hash, edge/lane/vehicle ID nếu có; x/y m, orientation độ SUMO, class, speed m/s, signal/lane state, sim_time_s | V2 snapshot lấy mẫu; fixture sparse lane vehicles theo frame, ID và hướng null |
| Forecast | Pinned HistGB trên V2 | Feature end, issue/target, horizon, coverage, source, confidence range nếu hiệu chuẩn | Interval null; overlay tách lớp, ẩn hoặc đánh dấu stale khi vượt TTL; H30/H60 blocked |
| What-if | Run mới hợp lệ hoặc evidence có hash | Base/variant run, paired seed/load, graph, cutoff, KPI và coverage | Hiện research pilot. Hai màn hình khóa t theo mạng, không đồng bộ khi graph khác |

Văn Thánh V2 dùng UTM 48N WGS84, netOffset (-686041,30 m, -1192430,20 m) theo SUMO location. EPSG:32648 và offset lưu trong network adapter; chuyển sang WGS84 qua inverse projection/trừ offset đã kiểm tra bằng đối chiếu điểm góc trước khi hiển thị map. Fixture dùng local metres, gốc giả lập, không gắn map WGS84. Unity nhận x_U = x_S−origin_x, z_U = y_S−origin_y, y_U = độ cao nếu có; nếu địa hình phẳng chọn 0 với trường source riêng. Góc SUMO theo chiều kim đồng hồ từ bắc, ánh xạ yaw quanh trục Y sau khi kiểm tra cardinal directions và hệ toạ độ scene.

Playback speed là t mô phỏng trên giây phát, UI 0,5×/1×/2× theo cùng timeline. Chỉ nội suy vị trí render giữa hai frame thực cùng ID, lane network và đoạn liên tục. Với frame slot không có ID, hiển thị frame rời hoặc làm mờ. Signal và state FSM giữ giá trị có timestamp, không nội suy. Null, drop và out-of-order có marker. Không tạo quỹ đạo từ đoạn cảnh animation. Unity scene dành cho Phase 04+.
