# Worker SUMO riêng

Supervisor nhận claim SQLite, khởi động `python -m services.backend.worker <generated-run-id>` với argv cố định, không shell. Worker kiểm trạng thái VALIDATING và OS lease trước khi nạp request từ SQLite rồi gọi `services.unified.orchestrator.live()`. SUMO và TraCI vẫn dùng runner hiện hành. Dataplane read-only observer được gọi sau cổng an toàn và checkpoint đã xác nhận.

Event tiến độ, timeout mặc định 240 s và cancel marker ngoài run path. Worker có giới hạn thoát có kiểm soát. Khi đã chờ quá gây lỗi/timeout, supervisor chỉ thu dọn tiến trình thuộc cây worker nó đã khởi tạo. Dữ liệu dở dang giữ lại. Lượt thành công được kiểm file set và SHA trước khi lưu reference artifacts. Test fixture checksum và science parity xem gói pilot.
