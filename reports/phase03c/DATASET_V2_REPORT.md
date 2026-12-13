# Dataset V2

| Thuộc tính | Giá trị |
|---|---|
| Dataset | `traffic03c-v2-d5f271f0b4b27868`, 888.110 dòng, 60 giây/phút |
| Toàn mạng | 1.016 nút SUMO, 1.942 cạnh hướng, 2.926 kết nối chuyển hướng |
| SHA-256 mạng | `76ec65afc81fc219875c07853e5c5fbd0e2a330b76f24088c1f25fb2f5392dd5` |
| Phân vùng | 18 train, 7 validation, 5 test. Tái dùng 12 run train/validation cũ, thêm 18 run mới được chấp nhận |
| Nguồn | SUMO 1.29.0, nhu cầu tổng hợp S0, hình học OpenStreetMap © OpenStreetMap contributors, ODbL 1.0 |
| Xác minh tái dựng | 4/4 checksum Parquet, cùng định danh dataset |

Hai cấu hình JSON đăng ký profile, load, seed chính/dự phòng và dừng. Các đợt lần lượt có 8 pilot và 6 mở rộng được chấp nhận, rồi 1 pilot và 3 mở rộng độ phủ được chấp nhận. Đợt độ phủ được đăng ký sau khi xem cổng mô phỏng, trước khi fit hoặc xem sai số dự báo. Các lượt gốc vẫn nằm trong ledger. 30 run gần mức tham khảo 32, với mục tiêu thống kê nêu trong báo cáo holdout.

Cổng chọn giữ 95% hoàn tất trở lên, teleport tối đa 2% lịch xe, không có va chạm; RAM khả dụng tối thiểu 1,5 GiB, dung lượng tối thiểu 10 GiB và 160 s/run. Lịch pilot gốc có ngưỡng mở rộng tối thiểu 6 run và tổng tường đồng hồ 200 s (đo 103,668 s tính cả lượt bị loại); pilot bổ sung dùng tối thiểu 1 run và 160 s. Giữ bộ 10.000 chuyến Phase 02/03AB và các lượt ngoài phân phối ở ngoài cohort. V2 chưa bổ sung một họ bất thường ngẫu nhiên riêng hoặc sự cố đường; đây là giới hạn miền S0.

`dataset.json` giữ hash ledger, từng manifest, telemetry và snapshot. `v2-registration.json` lưu allowlist, split, loại phần test cũ và các lượt bị từ chối. Bản raw OSM giữ attribution, giới hạn nghiên cứu địa bàn và đầu vào tái tạo. [Giấy phép OSM](https://www.openstreetmap.org/copyright) · [Chỉ mục bằng chứng](EVIDENCE_INDEX.md)

Hai plan seed giữ nguyên byte khi checkout qua `.gitattributes`, để SHA-256 khớp ledger đã đăng ký.
