# Kiểm thử Phase 04

| Kiểm tra | Kết quả |
|---|---|
| Tiếp nhận | 1.082 mục ZIP, 1.081 checksum nội bộ, CRC và SHA ZIP hợp lệ. 111 ID đúng và model pin 51 artifact hợp lệ. |
| Pytest trước khi chỉnh | 192 PASS trong 29,85 s |
| Pytest trên bản nghiệm thu | 226 PASS trong 31,17 s, gồm 34 ca mới. Một cảnh báo Starlette về adapter HTTPX của TestClient. |
| Lint | Ruff PASS với nhóm tệp Python được thêm hoặc chỉnh |
| SQLite | Migration, WAL, transaction rollback, idempotency concurrency, queue, lock, database hỏng |
| An toàn và riêng tư | Host/origin/body, expiry/revoke, file allowlist và traversal |
| HTTP và WebSocket thật | Xem kết quả pilot, recovery, screenshots và benchmark. |
| ETA và CRS | Legacy trace ETA cực trị tái lập, guard kiểm bằng regression. Văn Thánh round-trip qua WGS84. |

Rà soát ban đầu gặp lỗi offset journal khi record chưa đủ dòng, test WebSocket dùng Host mặc định của TestClient và kiểm verifier gặp xung đột biến tên file. Các lỗi được sửa, bằng chứng và phép thử lại có trong `work/`. Kết quả field, người dùng thật và cả hành lang V2 vẫn ngoài phạm vi.
