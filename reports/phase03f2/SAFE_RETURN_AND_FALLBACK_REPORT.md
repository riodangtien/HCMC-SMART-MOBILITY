# Trả làn và phục hồi

Off condition tạo cảnh báo trả làn. Giữ restricted cho đến khi đủ warning, connector/làn trống, tín hiệu đỏ và quyền hiện tại đọc được. Xác nhận permissions mixed bằng readback. Incident khi active chuyển FALLBACK, giữ lớp đang có; sau hồi phục quan sát mới, cảnh báo lại ≥180 s trước RETURN. Dữ liệu quan sát chưa hợp lệ không được dùng để ghi lệnh trả làn.

Watchdog 400 s từ lỗi recovery đầu, có timeout riêng return clearing. Socket mất hoặc quyền không xác minh được tạo manifest FAILED, giữ last known permission cùng cờ current unverified, thu và đóng tiến trình theo khả năng. Trace riêng ghi lỗi thực thi và không coi cảnh báo phục hồi là trạng thái bình thường.
