# Kiểm thử và độ lặp

- 78/78 trước khi sửa mã. Cuối kỳ 87/87, gồm 9 nhóm test mới cho timestamps, cửa sổ cố định, tách D1/D2/D3, chi phí, KEEP_ORIGINAL, closure, forecast future/stale/horizon, bảo toàn ID, deterministic acceptance, secondary peak, calibration và replay legacy.
- 8 lượt development, 4 reference, 4 validation, 16 độc lập, 1 sensitivity, 2 S1 V2 và 2 S1 fixture. Xác minh current graph, original/adjusted manifest và cohort. Phép thử xóa ID bị phát hiện.
- Replica D3 fixture giữ cùng hash original/adjusted, events, trips, network, queues và edge series. Nhật ký decision khớp sau bỏ latency. Tiêm mất socket thật ở giây 60 dừng SUMO với FatalTraCIError, lưu run failed và đọc replay partial.
- Lượt development đầu lộ sai số làm tròn ở giới hạn ±30 phút. Lưu log và manifest thất bại; sửa so sánh với dung sai và chuẩn hóa giờ tới hai chữ số thập phân, chạy lại cùng seed. Không loại dữ liệu bất lợi ở independent.
- Demo query và D4 fallback, live D2 tùy chọn p/c, legacy v3 và recorded replay đã chạy. Ruff toàn bộ file Python Phase 03E.2 qua. Không tuyên bố test dự báo dài hạn hoặc giao diện/tài khoản thật.

Minh chứng `work/preflight-pytest.log`, `work/final-pytest.log`, `work/verification/gate.json`, stage logs, `work/lint.log` và các manifest có SHA-256.

Chạy lại trên commit kỹ thuật bàn giao ghi tại work/verification-final/gate.json và work/final-pytest.log.
