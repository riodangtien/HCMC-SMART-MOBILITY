# Dashboard Smart Traffic

Các hàng bám Hình 5.1–5.5, Ch. 5. Trạng thái chung của mỗi màn hình: loading trước khi có clock/manifest hợp lệ, error có mã và giữ last-known timestamp, empty khi scope hợp lệ nhưng thiếu mẫu, unavailable mờ hoặc ẩn lớp. Gắn LIVE SIMULATION hoặc RECORDED REPLAY ở cả bản đồ và KPI; replay khóa thao tác thay chính sách.

| Màn hình | Nguồn và trường có | Còn thiếu | Biểu đồ / map layer / thao tác |
|---|---|---|---|
| 5.1 Trung tâm điều hành | Run/network, edge speed, classification, clock, KPI V2 | Dòng quan sát toàn thành phố, TTI/alert theo chuẩn hiện trường, capacity theo giờ | Bản đồ edge status, thẻ tốc độ và completion, chọn run/map time; zoom vùng Văn Thánh |
| 5.2 Giám sát nút và tín hiệu | SUMO phase state, native timeline, queue, reason một nút V2 hoặc hai nút fixture | Camera, độ tin cậy ngoài mô phỏng, quyền áp dụng thật | Layer node/TLS, queue theo pha; chọn site, kiểm tra logic rồi mô phỏng |
| 5.3 Làn ưu tiên động | Fixture lane ID/shape, actual/proposed, warning, synthetic V/C/priority ratio, lý do, readback | DPLA V2, mạng 48 trục và năng lực đo thực | Strip map fixture, bands, state timeline; click checkpoint, hiện nguồn dự báo |
| 5.4 Digital Twin Scenario Lab | Seed/network, hai result cùng scope, frames sparse, event IDs, graph and cutoff | Unity scene, streaming domain live và bất định What-if | So hai run, scrub t, bật lớp lane and signal, hiển thị COMPARE không tương thích khi lệch graph/seed/load |
| 5.5 Báo cáo KPI | Completed, person/vehicle-delay, coverage, bóc theo nhóm, artifact SHA | 12 tuần quan sát, mục tiêu năm, hiệu quả toàn thành phố | Chart cohort theo arm và seed, group filter, map nguồn phạm vi nhỏ, xuất evidence |

KPI toàn cohort ghi rõ mẫu số, cận dưới nếu censoring, đơn vị và kỳ so. Chỉ số trong báo cáo gốc minh họa nội dung màn hình.
