# Kiến trúc routing Phase 03E.1

1. `RouteGraph` nạp network hash, turn rules, quyền làn và bảng chuyển động theo lớp xe.
2. `RouteEngine` xác thực query về vị trí tổng hợp, lớp, phiên bản graph, snapshot và chế độ road. Chọn R0–R3 và so chi phí cùng đơn vị trong từng policy.
3. Dijkstra/A* và Yen tạo tuyến hợp lệ theo graph đóng băng tại lúc truy vấn. Thẻ ETA, phương án đường ngắn proxy và lý do quay về baseline được trả cùng metadata từng cạnh.
4. `LiveRouter` thuộc TraCI owner duy nhất. Chọn nhóm dựa trên seed, đánh giá tuyến đang đi và truy vấn khi đủ chu kỳ; kiểm tra cùng đích, stop, prefix, lane và cooldown trước khi gọi setRoute.
5. Bộ xuất ghép kết quả SUMO với cohort lịch xuất phát, lưu manifest, route events, snapshot, forecast và KPI. Mã v2 replay giữ nhánh legacy riêng.

S2-ROUTING-PILOT dùng S0 native fixed. Không đổi pha để cải thiện routing. Mọi query và chuyển tuyến phục vụ mô phỏng riêng; điểm đi và điểm đến lấy từ OD tổng hợp.
