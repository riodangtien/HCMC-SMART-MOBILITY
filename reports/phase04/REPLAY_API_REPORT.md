# Replay và lấy artifact

API hỗ trợ unified runs v1, F2 fixture native v1, routing v3 và departure v4 từ alias đã định sẵn. `GET /v1/runs/{id}/replay` nhận cursor, time range, kind và max 100 events. Native response giữ khác biệt payload/version và product ETA bị ẩn khi chưa kiểm chứng. Trả RECORDED REPLAY hoặc báo lỗi thiếu/hỏng, không thay cho lượt live thất bại.

`GET /v1/runs/{id}/artifacts` liệt kê metadata allowlist. `/artifacts/{artifact_id}` trả manifest đã lọc hoặc loại bảng KPI an toàn, không nhận đường dẫn do client chỉ định. Gate chặn traversal, Windows reparse/symlink, hash và file set sai. Test pilot làm hỏng file trip của riêng pilot, xác minh 409, rồi khôi phục byte gốc.
