# Đặc tả chi phí đoạn đường

| Đầu vào | Xử lý |
|---|---|
| Length và tốc độ free-flow | Mét chia tốc độ hợp lệ m/s. Không dùng V/C chưa xác minh trong hàm cost. |
| Observed traffic | Ghép phút đã đóng hoàn chỉnh; mean speed theo số giây-xe quan sát. Cạnh không có mẫu bị ghi thiếu. Giới hạn ETA theo road speed và max vehicle. |
| Zero speed quan sát | Ghi `observed_stopped_proxy`. Cost bằng free-flow cộng 45 giây synthetic do thời gian chờ chưa kết thúc; không tạo tốc độ giả. |
| Queue, waiting, đèn | Ghi riêng dưới dạng KPI. Tốc độ đã phản ánh phần chờ mà SUMO quan sát được nên không cộng lại signal delay hay số xe trực tiếp. |
| Forecast | Kiểm identity, graph, schema, age, horizon và support mỗi edge. Không đủ điều kiện, ghi lý do và fallback observed → free-flow. |
| Closure | Loại cạnh khỏi search và khỏi tuyến sắp áp. Trạng thái đóng đã biết giữ đến khi nhận snapshot thay thế cùng graph. Pilot live không đóng đường; ca đóng được thử trên query fixture riêng. |
| Stale, future, mismatch | Snapshot >60 giây hoặc sau thời điểm query không dùng cho tốc độ; sai graph query báo lỗi. |
| Unreachable, chi phí lạ | Trả trạng thái unreachable, không sinh đường tắt. Khóa chi phí hữu hạn, không âm. |

Đơn vị chi phí tối ưu R0 là mét, R1–R3 là giây. R0 vẫn trả ETA riêng theo đơn vị giây. Giới hạn detour được tính theo tỷ lệ so với tuyến ngắn nhất hợp lệ tại lúc truy vấn. Cắt cận tuyến tối đa từ danh sách Yen nên số phương án trả có thể giảm khi detour nhỏ.
