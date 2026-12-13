# Feature Engineering và graph

Bài toán chính dự báo tốc độ của cạnh có hướng ở horizon 300/900 giây, đơn vị mô hình m/s, báo cáo km/h. SUMO là nguồn đích. Không huấn luyện hoặc đánh giá dự báo lưu lượng, mật độ, phân loại quá tải trong Phase 03A–03B.

| Nhóm | Định nghĩa |
|---|---|
| Khoảng hiện có | Khoảng đủ 60 s đã đóng. Tốc độ, mật độ, lượt vào/rời cạnh, thời gian chờ, vehicle-seconds/60 cho số xe trung bình |
| Lịch sử | Lag đúng 1, 2, 3 phút; mean/std/số mẫu trên hiện tại và 3 phút trước, giữ null khi thiếu |
| Không gian | Tốc độ và số mẫu cùng timestamp ở cạnh vào, cạnh ra và tới 4 cạnh lân cận gần midpoint trong 120 m |
| Graph | 1.016 node, 1.942 edge, 2.926 chuyển hướng, 7.740 cặp spatial có hướng. Chuẩn ID string, chỉ số theo edge ID sắp thứ tự; tâm và bearing từ tọa độ mạng, cạnh có to/from node, độ dài, giới hạn và số làn |
| Tín hiệu | Snapshot đúng lúc đóng khoảng, lấy ký tự chương trình theo linkIndex của SUMO và tỷ lệ link xanh `g/G`; thiếu dữ liệu giữ null. Chỉ dùng trạng thái tức thời, không dùng chương trình dự kiến tương lai. |
| Context | Profile và tải đã khai báo, tín hiệu sin/cos giờ giả lập, cờ hiện tại tốc độ <50% giới hạn, road type để phân nhóm |
| Provenance | run_id, network_version/hash, seed, time interval, edge index, data_coverage, data_source và checksum |

Graph topology và geometry dùng chung giữa các split; không học embedding từ test. Spatial không đại diện hướng cho phép rẽ, giữ bảng riêng với directed adjacency. Ghép target exact same run/edge, t+h. Lag/rolling và neighbor không nhìn qua sau t. Xe chưa xuất phát hoặc ngưỡng cắt có thể làm lưới thiếu; không xem mất dữ liệu là đường rỗng có tốc độ 0.

Test thay giá trị sau t không đổi lag/rolling ở t, ngăn trùng edge-time và key graph lệch. Dataset xuất `features.parquet`, `edge-index.parquet`, directed và spatial adjacency. Có thể nối ở Phase 04 bằng cùng input schema và hash, chưa mở API.
