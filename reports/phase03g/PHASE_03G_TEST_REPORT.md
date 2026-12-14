# Báo cáo kiểm thử Phase 03G

| Kiểm tra | Kết quả |
|---|---|
| Intake và checksum | PASS, xem intake.json và preservation.json |
| Pytest trước thay đổi | 163 PASS trong 31,25 s |
| Pytest toàn repo | 192 PASS trong 30,92 s, gồm 29 case 03G mới |
| Pilot | 17/17 trùng expected, gồm 12 COMPLETED, 3 BLOCKED, 1 FAILED có chủ đích và 1 CANCELLED |
| Schema | 924 event thử qua PowerShell Test-Json |
| Pilot H15 | 12/12 completed; 1.440 chuyến theo tổng arm, 360 hành trình ghép seed |
| Replay | Native archived + unified: PASS |
| Data parity | Bốn file khoa học của repeat S3 cùng SHA |
| Ruff, Git whitespace | PASS đối với nhóm tệp 03G và runner có chỉnh |

Cấu hình test mục này dùng SUMO loopback. Bộ kiểm thử đảm bảo đường dẫn mô phỏng; ETA field và non-inferiority vẫn ở trạng thái BLOCKED. Run thử phát hiện lỗi mảng KPI đã được bảo toàn trong log phát triển và đã có test hồi quy.
