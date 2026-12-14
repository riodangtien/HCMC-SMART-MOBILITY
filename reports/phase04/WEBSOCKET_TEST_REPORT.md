# WebSocket, hỗ trợ reconnect và polling

`WS /v1/runs/{run_id}/events?after=sequence` phát `event`, `heartbeat`, `gap` và `terminal`. Chỉ domain event tăng sequence. Khi reconnect lấy sequence cuối đã chấp nhận. Cursor vượt head hoặc mất dãy trả gap rõ. Journal chưa xuống dòng giữ offset để đọc lại, có test hồi quy. Không chuyển ngầm sang replay.

Server phát từng page tối đa 32 domain events, mỗi lần gửi có deadline 2 giây, 8 subscriber mặc định và inbound queue 4. HTTP dùng `GET /v1/runs/{id}/events` với page giới hạn và `data_age_s`. Chặn origin không trùng loopback. Kiểm thử reconnect S0 bằng socket thực. Bài kiểm thử capacity giữ subscriber chưa đọc, thử subscriber thứ hai, xác nhận từ chối, giải phóng và thử lại. Chưa xác lập SLO cho nhiều client cùng đọc tốc độ cao.
