# Data projections cho năm Dashboard

| Màn hình | Endpoint / dữ liệu | Còn thiếu |
|---|---|---|
| 1 Trung tâm điều hành | `/v1/dashboard/1`, clock, map, classification, KPI đã ghi, alert stream | Độ phủ thành phố, dữ liệu quan sát gốc |
| 2 Giám sát nút | `/v1/dashboard/2`, junction geometry, confirmed signal, controller traces | Queue live theo pha chưa chuẩn hóa, camera và thao tác điều khiển thật |
| 3 DPLA | `/v1/dashboard/3`, lane geometry, DPLA view/time, trạng thái và warning | Văn Thánh vẫn BLOCKED |
| 4 Scenario Lab | `/v1/dashboard/4`, config/seed, timeline, replay, đường dẫn What-if | So sánh UI đồng bộ và Unity scene |
| 5 KPI nghiên cứu | `/v1/dashboard/5`, KPIs, links model/export, nhóm person-delay mô tả trong ZIP | Fairness non-inferiority, báo cáo tuần và hiệu quả thực địa |

Tất cả có run scope và network checksum. Đọc live status kèm stream và kind khi đang chạy. Schema hiển thị NULL/EMPTY/UNAVAILABLE khi thiếu. Thiết kế địa lý và UI chính thức tham chiếu Hình 5.1–5.5.
