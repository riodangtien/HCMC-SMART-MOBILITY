# Domain streaming đang chạy

Streams live xác nhận cùng SUMO clock, dùng JSONL native event projection trên đúng run/network/policy. Mặc định lấy mẫu 30 giây mô phỏng và có frame đầu, tối đa 24 xe/frame lấy có thứ tự. Signal phát khi giá trị đổi tại mẫu và phát toàn bộ mỗi 10 mẫu. DPLA phát chuyển trạng thái ngoài chu kỳ mẫu, có provenance. Simulation status và kết quả KPI cuối vẫn có khi tắt streaming.

- Vehicle position, orientation, speed và IDs từ TraCI, cùng signal state xác nhận. Fixture DPLA đọc lane state/occupants sau gate.
- Forecast và current classification dùng closed minute native, routing là events có cost/quality gate. Departure và CMS là summaries từ quyết định chuẩn bị đã ghi trong lúc run đang hoạt động.
- KPI live có đồng hồ/hoàn tất quan sát, bản sealed cuối có tổng số và delay khi định nghĩa nguồn hỗ trợ. Stream giữ null cho trường thiếu.
- Client chậm không sở hữu worker. Ghi cảnh báo DOMAIN_PROJECTION_FAILED nếu projection không khả dụng, kết quả science tiếp tục được giữ ở native files.

Hai lượt S3 cùng seed đã đối chiếu SHA science. Độ trễ phát sự kiện đo theo wall UTC từ lúc ghi event tới client nhận, không đồng nghĩa độ trễ thực địa. Xem benchmark.
