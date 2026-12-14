# Scenario Orchestrator

Validate scenario/network/load/seed/model/reference trước khi mở SUMO. Mỗi ID có thư mục tạo độc quyền. State machine VALIDATING → RUNNING → COMPLETED/CANCELLED/FAILED, hoặc BLOCKED trước start. Đọc `status.json` ghi thay thế nguyên tử, xem journal theo sequence. Cancellation là yêu cầu tới checkpoint sau giây đã xác nhận; cổng safety và kết thúc SUMO có thẩm quyền. Sau fail-stop, phục hồi bằng run ID mới có kiểm tra lại đầu vào. Không cấp suy luận khoa học cho run dở dang.

Thứ tự hiện thực: chuẩn bị demand và kế hoạch pre-trip → mở SUMO → mỗi giây duy nhất simulationStep → xác nhận đồng hồ/sự kiện bất lợi → controller, closed-minute forecast và quyết định theo runner → cổng lane nếu fixture → quan sát, checkpoint → cuối lượt chuẩn hóa sự kiện và KPI → kiểm tra hash → replay. Các công cụ cũ dùng cùng behavior khi không truyền checkpoint. Hệ thống chạy offline trên loopback TraCI. Không chuyển sang replay khi live lỗi.
