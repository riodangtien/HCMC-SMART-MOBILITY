# Nghiệm thu Phase 04

**Backend nghiên cứu HCMC Smart Mobility đã chạy trên Windows qua loopback.** Launcher Windows, FastAPI, SQLite, quản lý run, một SUMO worker, WebSocket và mock consent đã bàn giao. Console thử nghiệm mở bằng trình duyệt, Swagger và OpenAPI hoạt động dùng tài nguyên local.

- **Kiểm chứng:** 192 bài hồi quy đạt trước thay đổi và 226 bài đạt trên bản nghiệm thu. Kịch bản V2 S0, S1 một nút, S2 routing/departure, S3 fixture và S3-off đều được thử qua HTTP. Ca hủy và phục hồi sau khi ngắt đã kiểm tra, bốn tệp khoa học giống nhau theo SHA trong cặp stream on/off. [Nghiệm thu API](END_TO_END_API_TEST_REPORT.md)
- **P0 ETA:** Tái lập nguyên nhân sai số từ edge 31,11 m chia cho tốc độ gần 0 m/s. Product API trả ETA_UNAVAILABLE khi không qua guard. Khoảng ETA 90% chưa được hiệu chuẩn. [Điều tra ETA](ETA_QUALITY_GUARD_REPORT.md)
- **Chạy và bàn giao:** `CHECK_SYSTEM.bat`, `START_BACKEND.bat`, `STOP_BACKEND.bat`, mặc định 127.0.0.1:8000. Gói ZIP có logs HTTP/WebSocket, OpenAPI, ảnh thực, SQL, code, replay và SHA. RTM giữ 111 yêu cầu, 23 milestone. [Launcher](LOCAL_LAUNCHER_GUIDE.md) · [Tái lập](REPRODUCIBILITY_REPORT.md)
- **Giới hạn:** H30/H60, D4, DPLA Văn Thánh, fairness non-inferiority, định danh thật và multimodal vẫn chưa khả dụng. API projections đi trước Dashboard, Citizen App và Unity. [Điểm chặn](REMAINING_BLOCKERS.md)

Phase 05A dừng ở kế hoạch visual identity và design system. Thiết kế sản phẩm và Track A chờ phê duyệt riêng. [Kế hoạch Phase 05A](PHASE_05A_DEVELOPMENT_PLAN.md)
