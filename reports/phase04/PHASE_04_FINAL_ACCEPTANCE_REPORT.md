# Nghiệm thu cuối Phase 04

**PASS cho phạm vi Windows localhost đã kiểm chứng.** Đã chạy thật qua BAT, Chrome, HTTP, WebSocket, SQLite và SUMO. Các run lỗi hoặc hủy giữ đúng trạng thái. Sau kiểm tra, STOP đóng instance nghiệm thu. Mở lại bằng [START_BACKEND.bat](../../START_BACKEND.bat) rồi vào http://127.0.0.1:8000/.

| Cổng | Kết quả và minh chứng |
|---|---|
| 1–3. CHECK, START, STOP | PASS. Sai Python/cổng được phát hiện, STOP đúng process, START lặp giữ instance |
| 4–8. FastAPI, Swagger, health, DB, catalog | PASS. Response thực, Chrome render, DB v1/WAL và OpenAPI |
| 9–10. SUMO và AI | PASS. S0, S1, S2 route/departure, S3 fixture, S3-off. Forecast, classification, CMS/DPLA trong phạm vi |
| 11–12. WebSocket | PASS. Progress, domain, heartbeat, cursor, reconnect, terminal. Độ trễ được báo theo từng ca |
| 13–15. Cancel, replay, export | PASS. Cancel RUNNING, 409 cho cancel terminal, replay sau restart, export SHA và CRC |
| 16–17. Mock và revoke | PASS. Scope tổng hợp, tới hạn, revoke/logout và guest |
| 18. Bảo mật | PASS trong phạm vi host/origin, input, truy xuất artifact và mock đã thử |
| 19. Regression | PASS. 192 lõi và 229 toàn repo |
| 20. Toàn bộ launcher | PASS. Chrome thấy run ID, RUNNING, KPI, replay và tải ZIP |

Windows Job Object xử lý orphan. Launcher xác minh PID và cổng. Các kịch bản bị chặn giữ nguyên. Phase 05A đủ đầu vào kỹ thuật để xem xét và vẫn chờ phê duyệt.

[Runtime](PHASE_04_RUNTIME_VERIFICATION_REPORT.md) · [Sửa lỗi](PHASE_04_REPAIR_LOG.md) · [WebSocket](PHASE_04_WEBSOCKET_VERIFICATION.md) · [Phase 05A](PHASE_05A_READINESS_REPORT.md)
