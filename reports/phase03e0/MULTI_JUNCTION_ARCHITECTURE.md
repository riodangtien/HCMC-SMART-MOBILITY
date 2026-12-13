# Điều phối ba nút trong SUMO

`SignalNetwork` nhận một kết nối TraCI từ engine. Engine là chủ duy nhất của `simulationStep`. Sau mỗi tick, lần lượt đọc và xác minh trạng thái thực tại C0, C1, C2. Quan trắc từ các subscription dùng cùng mốc mô phỏng; một thao tác chỉ thay thời gian còn lại của green tại site hiện hành. Ghi per-site stream để tránh nhập nhằng link index. Nếu một monitor phát hiện trạng thái sai, engine dừng phiên và ghi lại lý do.

Mỗi `JunctionController` có `SafetyGate` và `PhaseTransitionManager` riêng. Điều phối dựa trên lane chung a1/a2 và tải xuống tiếp theo. Max-pressure dùng hàng chờ, thời gian chờ giới hạn và đối áp hạ lưu. Cặp forecast-off/on dùng cùng điều phối occupancy hạ lưu. Khi thiếu support đều hai pha, hoặc hiệu ứng dưới ngưỡng đăng ký, forecast-on dùng cùng công thức feedback với forecast-off. Model tổng hợp là persistence đóng phút. HistGB chỉ chạy trên graph V2 đúng pin.

Proposal hết hiệu lực nếu dữ liệu stale hoặc thiếu detector. Gate có thể bác tăng green khi hướng xuống gần tràn hàng, hoặc bác chuyển sớm sang hướng đang nghẽn. Nếu có lỗi detector hoặc policy, controller trở về native và giữ fallback đến hết lượt. Kênh phép đo luôn phân biệt proposed/approved/execution với timeline đèn thực, sự kiện và KPI.
