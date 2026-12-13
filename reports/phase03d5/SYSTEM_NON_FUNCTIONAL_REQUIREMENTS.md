# Yêu cầu phi chức năng

| ID | Thuộc tính | Cổng đề xuất và minh chứng hiện tại |
|---|---|---|
| NF-01 | Offline/local-first | Chuẩn bị bundle theo checksum, replay từ bản sao sạch khi tắt Internet. Hiện CLI local, chưa full web/app/Unity. |
| NF-02 | Hiệu năng và tài nguyên | Baseline máy i5-12400F, RAM 16 GB, RTX 3050 6 GB. Đo riêng simulation throughput, decision P95, event lag, tải RAM/VRAM, FPS, thời gian mở app và dữ liệu cache. Pilot CPU có P95 forecast-on tối đa 8,086 ms theo run. Ngưỡng mới đề xuất 30 FPS view nhỏ và buffer RAM ≥2 GiB, cần đo trước chốt. |
| NF-03 | An toàn mô phỏng | Zero vi phạm actual safety theo phạm vi được test, dừng có manifest khi mất kết nối hoặc xung đột. Không expose điều khiển vật lý. |
| NF-04 | Tính toàn vẹn | File đầu vào có hash và version. Kiểm run key, thời gian đơn điệu, schema, units, graph, model pin, SHA export và xử lý artifact hỏng. |
| NF-05 | Data quality | Stale, sparse, missing và N/A không nội suy thành thật. Live/replay, observed/simulated tách label, hiển thị age và last update phù hợp. Không hiện forecast như pha hoặc speed actual. |
| NF-06 | Kiểm soát local | Bind loopback; chọn quyền tối thiểu theo role và scope. Không server control endpoint cho renderer, không symlink/path traversal hoặc object access sai owner. Thiết kế allowlist export và hạn chế kích thước job/input. |
| NF-07 | Quyền riêng tư | Mock identity chỉ chứa claim tối thiểu synthetic theo chuyến và mục đích. Tách dữ liệu research, không identifiers thật, tắt upload/telemetry ngoài máy khi demo. Giảm metadata/log output. |
| NF-08 | Tiếp cận | WCAG 2.2 AA mục tiêu. Keyboard, focus visible, thông báo trợ năng, color-independent, 200% zoom, text alternative, reduced motion, map table fallback. |
| NF-09 | Khả năng bảo trì | Module hướng dữ liệu rõ, tách CLI/controller/API/render. Versioning và deprecation có regression, schema có consumer contract và chạy lại artifact cũ. |
| NF-10 | Audit và khoa học | Reproduce seed/window, quyền nguồn, số liệu âm, coverage, lỗi, data class, run logs. Trong báo cáo dùng run/participant phù hợp làm đơn vị, không gộp mẫu phụ thuộc. |
| NF-11 | Chịu lỗi và khôi phục | Bounded queue, stop sớm và archive log, restart không ghi đè, replay mode đã xác minh. App mất feed giữ timestamp stale và offer retry, không đóng nhãn live sai. |
| NF-12 | Quốc tế hóa và truyền thông | tiếng Việt chuẩn dấu, locale Asia/Bangkok, ISO UTC trong lưu trữ, decimal/unit nhất quán, nội dung demo không dùng nhận diện nhà nước chính thức. |

[WCAG 2.2](https://www.w3.org/TR/WCAG22/) · [Kiến trúc và kiểm soát](REVISED_SYSTEM_ARCHITECTURE.md)
