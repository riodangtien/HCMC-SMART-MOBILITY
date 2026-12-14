# Bảo vệ backend local

- Launcher bind 127.0.0.1, vô hiệu proxy headers tin cậy. TrustedHost chấp nhận hostname loopback, Origin và Sec-Fetch-Site kiểm same-origin, không mở CORS wildcard. WebSocket kiểm origin và subscriber capacity.
- Request DTO chặn field lạ, validate portable IDs, không echo value chứa dữ liệu nhạy cảm trong lỗi. Giới hạn body 32 KiB, rate mặc định 240 API request / phút, queue 8, một worker.
- Process argv dùng Python executable hiện tại và run ID generated. Không nhận shell, command hoặc path từ API. Artifact ID allowlist, kiểm SHA và từ chối reparse/symlink cùng traversal.
- Mock session cookie HttpOnly, SameSite Strict theo HTTP local. Lưu digest, TTL, revoke, purge. Logs tách lifecycle/operational, không ghi request body/cookie, Swagger offline.
- Các kết luận chỉ áp dụng laptop nghiên cứu single-user. Tài khoản Windows có quyền truy cập thư mục dữ liệu vẫn nằm trong trusted local operator boundary.
