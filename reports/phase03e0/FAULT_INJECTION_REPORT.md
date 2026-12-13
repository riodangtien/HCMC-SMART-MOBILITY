# Tiêm lỗi và fallback

Mỗi lỗi fixture tác động vào C1, trừ ngắt socket tác động chủ kết nối. C0/C2 vẫn được monitor trong các ca lỗi cục bộ.

| Tiêm lỗi | Kết quả quan sát |
|---|---|
| Stale state từ giây 60 | C1 ghi 1 stale_state và 317 latched_native_fallback, hoàn thành, 0 vi phạm đèn |
| Thiếu E2 trong snapshot | 1 missing_or_invalid_detector_state và 317 fallback đã latch, 0 vi phạm |
| Policy exception | 1 policy_exception:RuntimeError và 317 fallback đã latch, 0 vi phạm |
| Forecast unavailable | 254 lần C1 ghi thiếu hỗ trợ ở proposal green và tiếp tục feedback, 0 native fallback, 0 vi phạm |
| Ngắt socket thật ở bước 60 | FatalTraCIError, cả ba controller đánh dấu mất kết nối, manifest run failed dự kiến, replay partial qua kiểm tra hash |
| Xung đột, pha bất hợp lệ, sai clearance/timing | Unit test chặn proposal hoặc dừng monitor. Không tiêm lệnh ghi đèn sai vào SUMO. |
| Downstream congestion | Unit test giữ hoặc bác extension khi occupancy vượt ngưỡng. Pilot không phát sinh spillback proxy; chưa kết luận về giải tỏa nghẽn thực. |

Có log danh mục tại `fixture-controller.csv` và manifest, decision/actual timeline riêng tại bundle. Ca ngắt socket ghi trạng thái failed của mô phỏng và PASS của phép thử fail-stop. Lỗi dự báo phân biệt với lỗi cảm biến vì quan sát lane vẫn có thể điều khiển bằng feedback.
