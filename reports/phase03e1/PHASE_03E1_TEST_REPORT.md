# Kiểm thử Phase 03E.1

- 67/67 trước sửa mã trên intake `737d317`. 78/78 cuối cùng. 11 bài bổ sung kiểm Dijkstra/A*, connectivity/rẽ/vClass, vòng, no route/single route, cost và fallback, ETA censored, participation, cooldown, destination và replay hash.
- 10 lượt development, 40 lượt independent, 3 lượt chẩn đoán full-edge và một lượt manual demo. Audit độc lập kiểm 10.000 route tham chiếu trong demand và 1.613 lượt áp route (bao gồm baseline) theo lớp xe, endpoint và kết nối.
- Một lượt R2 fixture lặp lại khớp hash demand, quyết định, phút quan sát, chuyến, edge và thống kê network. Cây `work/verification-r1` lưu lần chạy đạt. Kiểm tra ngắt socket lần đầu thiếu metadata cấu hình phép thử, thoát trước giây 60. Sau sửa metadata, ngắt socket thật ở giây 60 được bắt dưới dạng FatalTraCIError và giữ manifest partial có checksums.
- CLI query, replay hai arm và replay legacy v2 đã chạy. CLI live dùng p=25%, c=50% độc lập pilot. Demo JSON dùng OD tổng hợp được nạp từ snapshot thật của mô phỏng fixture.
- Gate pháp lý/vận hành ngoài thực địa không được chạy. Pilot H15 độc lập, calibration ETA và dữ liệu hiện trường vẫn thiếu.

Bằng chứng gồm `work/preflight-pytest.log`, `work/final-pytest.log`, `work/routing-unit.log`, `work/verification-r1/gate.json`, `work/evaluation/graph-audit.json` và các stage logs.

Xác minh cuối trên commit kỹ thuật bàn giao ghi tại `work/verification-final/gate.json`. Ruff toàn bộ file Python thuộc Phase 03E.1 đã qua.
