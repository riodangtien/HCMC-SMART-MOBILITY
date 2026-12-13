# Baseline S0 Văn Thánh

**Synthetic baseline trên mạng OSM PROVISIONAL.** S0 dùng tín hiệu tĩnh, luật mô phỏng SUMO, 4 loại xe và nhu cầu giả định. SUMO là nguồn trạng thái duy nhất. Không tối ưu tín hiệu, điều hướng AI hoặc ưu tiên động. Mã nghiệm thu `32340955d5bf978d5094a534c739b518832b1277`, SUMO/TraCI 1.29.0, Python 3.12.15.

| Chỉ số | Tham chiếu 100 chuyến seed 42 | Tải 5.000 chuyến seed 42 | Stress 10.000 chuyến seed 42 |
|---|---:|---:|---:|
| Hoàn thành / theo lịch | 100/100 | 5.000/5.000 | 6.045/10.000 |
| Chưa hoàn thành, gồm chưa khởi hành | 0 | 0 | 3.955, gồm 1.681 |
| Mean / median / P95 chuyến hoàn thành (s) | 151,48 / 141,50 / 283,25 | 310,55 / 200 / 997 | 489,40 / 243 / 1.757,80 |
| Cận dưới bình quân thời gian hệ thống của toàn cohort (s) | 151,96 | 314,44 | 1.146,38 |
| Tốc độ mạng (m/s) | 12,30 | 5,84 | 1,62 |
| Tổng timeLoss (xe·s) | 2.738,19 | 908.267,95 | 6.067.728,60 |
| Hàng chờ tối đa tại detector (m) | 10,50 | 37,19 | 55,04 |
| Teleport starts | 0 | 34 | 410 |
| Cổng chất lượng | PASS | PASS | FAIL |

Nấc 10.000 dừng sau 4.500 giây mô phỏng. KPI thời gian chỉ dùng chuyến đã hoàn thành nên cần đọc với mẫu số và cận dưới của toàn cohort. Ở mức 5.000 vẫn có teleport. Đây là tải giả định theo profile và giới hạn cắt, không phải năng lực đường hoặc hiện trạng xác thực.

### Dùng cho Dashboard, Unity và AI về sau

Snapshot v1 lưu run ID, sequence, giây mô phỏng và các entity có ID, XY mét, hướng, tốc độ, chờ hoặc tín hiệu. Mỗi phút lưu toàn bộ đèn và tối đa 120 xe được lấy mẫu theo thứ tự ID, kèm số xe có mặt và số xe được ghi. Có cờ `--snapshot-limit 0` khi cần toàn bộ. Thống kê trip/edge/node dùng log và xuất SUMO đầy đủ, độc lập với giới hạn hình dung snapshot. E2 đo hàng chờ ở làn gần nút. Khoá graph bằng SHA-256 mạng.

Gói AI có 1.016 node, 1.942 edge và 2.926 liên kết cạnh. Với horizon 300 s, phép chia theo thời gian trên run 5.000 có 37/9/9 interval train/validation/test sau embargo. Horizon 900 s thiếu validation và test trên một run ngắn, nên giữ nhãn thiếu thay vì chia ép. Chưa huấn luyện và chưa có chỉ số dự báo.

### Hiệu chỉnh khi có dữ liệu được duyệt

Đếm tổng hợp theo hướng, loại xe và các khoảng cố định. Xác nhận hình học, hướng, số làn, pha và thời lượng dừng buýt trước khi chỉnh tham số nhu cầu. Giữ ca/ngày hiệu chỉnh và kiểm chứng độc lập, định trước tiêu chí, seed, KPI và quy tắc xử lý chuyến chưa hoàn thành. Bổ sung TTI hoặc V/C chỉ khi có chuẩn tự do/công suất phù hợp. Nguồn hiện có không đủ để làm bước này.

[Bản đồ phạm vi](../../outputs/phase02-final-plots/study-area.png) · [Biểu đồ S0 5.000 chuyến](../../outputs/phase02-final-plots/s0-charts.png) · [Bản đồ mật độ, tốc độ và cờ quá tải](../../outputs/phase02-final-plots/s0-heatmaps.png).
