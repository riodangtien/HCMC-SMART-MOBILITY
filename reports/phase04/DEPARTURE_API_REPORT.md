# Departure API

`POST /v1/departures` dùng Optimizer 03E.2 và lịch sử tham chiếu đã pin SHA. DTO có tuyến hợp lệ ban đầu, original departure, earliest/latest, as-of, preferred arrival, mode và opt-in. Cookie mock có consent scope schedule mới bật khuyến nghị khi opted in. Chế độ D0 dùng baseline, D1–D3 giữ các hạng chi phí và ngưỡng nghiên cứu cũ. Khi không có phương án tốt hơn hoặc thiếu consent trả KEEP_ORIGINAL. D4 bị chặn.

API trả original/proposed route, departure, delta, schedule penalty, source, reason, fallback và null ETA interval. Ràng buộc ±30 phút/phương thức được optimizer xác minh. Actual applied departure vẫn do runner thí nghiệm quyết định, endpoint là recommendation. Lượt pilot D3 ghi accepted schedule summary trong live stream.
