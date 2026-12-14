# SQLite metadata và migration

| Bảng | Dữ liệu / ràng buộc |
|---|---|
| runs | run_id duy nhất, scenario/network/request, timestamps, cancel flag, owner PID và thời điểm tạo, checkpoint sim time và sequence, chỉ một VALIDATING hoặc RUNNING qua unique partial index |
| idempotency | SHA-256 key, canonical request hash, run_id FK, insert cùng transaction tạo run |
| artifacts | Tuple run/artifact ID trỏ file đã kiểm, digest và size |
| mock_sessions | Cookie digest, alias tổng hợp, TTL UTC |
| consents | Phạm vi allowlist, TTL ≤ session, cascade khi logout hoặc expire |

Schema v1 theo PRAGMA user_version. Tạo schema trong một transaction và rollback khi lỗi. WAL và busy timeout 2 giây, một writer transaction ngắn, mỗi thread mở connection riêng. Ready kiểm tra quick_check và schema. Bản dữ liệu có version lạ bị chặn, không tự sửa DB hỏng. Khôi phục từ bản sao của metadata cục bộ dưới quyền operator, phát lại journal/manifest từ file gốc. Chưa có migration thứ hai hoặc downgrade phá hủy. Không lưu toàn bộ xe trong DB. SQL rollback, concurrency, lock, corruption, duplicate, reopen có pytest. [SQLite WAL](https://sqlite.org/wal.html)
