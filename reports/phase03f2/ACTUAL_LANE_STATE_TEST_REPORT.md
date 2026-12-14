# Xác nhận trực tiếp trạng thái làn

| Seed độc lập | Xác nhận restricted | Xác nhận mixed lại | Thời gian từ warning đến lệnh | Xe khác nhau quan sát trên làn restricted |
|---|---:|---:|---|---:|
| 94201 | Không đổi | Giữ mixed | Hai lần hủy đề xuất | 0 |
| 94202 | t=260 | t=1.862 | 200 s vào, 186 s trả | 28 |
| 94203 | t=266 | t=1.846 | 206 s vào, 181 s trả | 29 |

Bốn lệnh primary có lane + via trống, đèn entry đỏ, permission readback đúng và clock monotonic. Mỗi step sau lệnh quan sát class và permission. Hai chế độ đọc được là mixed với đủ bảy lớp và restricted bus/emergency/hov. Không lỗi class thực, không teleport hay collision trong primary. Kiểm độc lập 43 run, lưu cả thất bại tiêm lỗi. Không có lệnh cưỡng chế loại bỏ xe. Nguồn `verification.json`, `lane-timeline.jsonl` và `transport-events.jsonl`.
