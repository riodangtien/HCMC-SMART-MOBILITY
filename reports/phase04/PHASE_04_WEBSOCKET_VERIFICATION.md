# Xác minh WebSocket

Cắt kết nối ở sequence 40 khi SUMO còn RUNNING. Socket tiếp theo dùng cursor 40. So từng sequence và terminal checkpoint với DB. Không có mất hoặc trùng event trong các ca dưới đây.

| Ca | Đóng (s) | Handshake mới (s) | Từ ngắt đến event đầu (s) | Tuổi event p95 (s) | Sự kiện | Event/s |
|---|---:|---:|---:|---:|---:|---:|
| Trước, đóng chuẩn | 10.014 | 0.016 | 10.033 | 9.899 | 5256 | 375.2 |
| Trước, cắt socket | 0.001 | 0.007 | 0.011 | 0.161 | 5256 | 531.0 |
| Sau, đóng chuẩn 10 s | 10.015 | 0.011 | 10.029 | 10.023 | 5256 | 374.6 |
| Sau, cắt socket | 0.000 | 0.008 | 0.012 | 0.160 | 5256 | 543.5 |
| Sau, timeout client 0,5 s | 0.505 | 0.022 | 0.530 | 0.424 | 5256 | 555.4 |

Khoảng chờ 10 s tái hiện khi client ngừng đọc và giữ close timeout mặc định. Client đo dùng close timeout 0,5 s cho ca cố tình làm đầy bộ đệm. API theo dõi disconnect đồng thời với vòng gửi, không giữ queue domain riêng cho subscriber. Server đọc tối đa 32 dòng mỗi page, inbound high-water 4 và send deadline 2 s. Bộ đệm client có high-water 16, lần đo cuối thấy 15 frame đợi lúc ngắt. High-water là ngưỡng tạm ngừng đọc, một lượt nhận vẫn có thể đưa nhiều frame vào.

Peak RSS toàn cây backend/worker/SUMO 735.9 MiB. Pilot S0 có reconnect với age p95 281 ms. Ca slow subscriber giữ giới hạn admission và kiểm giải phóng slot. Đây là số đo một máy, chưa kết luận về nhiều client. [ASGI WebSocket](https://asgi.readthedocs.io/en/latest/specs/www.html)
