# Cổng an toàn làn

Gate kiểm transition allowlist, quyền ghi, warning ≥180 s, snapshot vật lý còn mới, lane+connector trống, entry signal đỏ và permissions khớp mode đã xác nhận. Gate không đọc điểm CMS để thay thế lane state. Adapter kiểm mỗi bước các xe đang ở làn không mâu thuẫn với class hoặc level được cấp và theo dõi lỗi Luồng SUMO. Collision/teleport hoặc class sai phải dừng lượt.

Không xóa xe để clearing. SUMO tắt time-to-teleport; collision action warn để observer lưu bằng chứng rồi fail-stop. Kiểm độc lập trace xác nhận đối với từng lệnh đủ 180 giây, connector trống, entry red và readback đúng, cùng telemetry về bất lợi. Các fault injection cờ sensor khác với sự cố quan sát thật trong SUMO. Đặc tả FSM và thiết kế phục hồi tiếp tục ở [State machine](DPLA_STATE_MACHINE.md).
