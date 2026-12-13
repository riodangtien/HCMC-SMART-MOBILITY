# Mô hình phương tiện S0

Tất cả tham số là **giả định synthetic** để kiểm thử, lưu trong `simulation/configs/vehicle-types.json`. Chưa có mẫu xe hoặc tham số hành vi TP.HCM đủ quyền sử dụng để hiệu chỉnh.

| Loại và SUMO class | Dài × rộng (m) | Tốc độ tối đa (m/s) | Gia tốc / giảm tốc (m/s²) | minGap (m) / tau (s) | lcStrategic, lcCooperative, lcSpeedGain, lcKeepRight |
|---|---:|---:|---:|---:|---:|
| Xe máy `motorcycle` | 2,0 × 0,8 | 16,67 | 2,4 / 4,5 | 1,0 / 1,0 | 1; 1; 1,2; 0,8 |
| Ô tô `passenger` | 4,5 × 1,8 | 16,67 | 2,2 / 4,5 | 2,0 / 1,0 | 1; 1; 1; 1 |
| Xe buýt `bus` | 10,5 × 2,5 | 13,89 | 1,1 / 3,0 | 2,5 / 1,3 | 1; 1; 0,5; 1 |
| Xe cấp cứu `emergency` | 5,6 × 2,1 | 16,67 | 2,0 / 4,0 | 2,0 / 1,05 | 1; 1; 1; 1 |

`sigma=0.5` là giả định chung. Lượt thăm dò dùng tau xe máy 0,95 s và ghi cảnh báo tại bước 1 s. Mô hình bàn giao dùng tau tối thiểu bằng bước 1 s, kèm điều kiện kiểm tra trong chương trình. Các run cấu hình cũ được giữ với hash khác. [SUMO Safety](https://eclipse.dev/sumo/docs/Simulation/Safety.html). Mỗi tuyến có xác minh quyền class; xe cấp cứu chỉ là class mô phỏng, không bật cơ chế ưu tiên của đề tài. Xe buýt dừng 20 giây tại một làn hợp lệ giữa hành trình nếu có, không phải vị trí/timetable tuyến thật. Chiều dài đường, lane và tốc độ cạnh tiếp tục chịu cấu hình nhập SUMO.

Mô hình sublane trước hết cần số đo bề rộng làn, vị trí xe theo ngang, hành vi chen làn và phân phối tốc độ. Phase 02 giữ mặc định lane-based, vì bật sublane với giả định chưa hiệu chỉnh có thể đổi độ trễ và áp lực tính toán. Xem [SUMO Sublane Model](https://eclipse.dev/sumo/docs/Simulation/SublaneModel.html).
