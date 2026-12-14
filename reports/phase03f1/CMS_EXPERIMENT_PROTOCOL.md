# Giao thức thí nghiệm đăng ký trước

Config tại commit `43bd821`. 480 chuyến seed 93151, cùng clock t=1000. Các ca được tạo theo mode, context, response và loại thiếu/thu hồi/mâu thuẫn. Consent của nhóm khách được bố trí theo block qua các mode để tránh đồng tuyến với một loại xe. Scope synthetic, các case độc lập không mang hồ sơ người.

| Nhóm | Kiểm thử |
|---|---|
| A | 10 biên/nút làm tròn, công thức tính tay, status và precision. |
| B | Cùng ca, bốn variants và P0 nhiệm vụ độc lập; so ngưỡng/ma trận khi cả hai có thể tính và loại P0 ra khỏi denominator. |
| C | Thay F bằng 0/5/10/20%, giữ tổng, so cặp đầy đủ và lượng mới có điểm. |
| D | Tỷ lệ abstain và mâu thuẫn theo mode, lịch, opt-in và mức đầy đủ, false P0 trên ground truth fixture. |
| E | Cùng seed 86121 theo từng mạng, same cohort hash và clock, đọc sáu runs đã hoàn thành S0/S1/S2. Occupancy low/base/high theo giả định, weight sensitivity riêng. |

Đơn vị E là run/mạng với chỉ một seed, nên trình bày mô tả. Giữ all-scheduled, completed và censored; chênh lệch cặp chỉ dùng cặp quan sát đủ và báo denominator. Không tạo sample survey. Một phép thử đầu phát hiện vòng mode và gate khách cùng chu kỳ làm thiếu đối chứng khách ngoài xe máy. Đã trải nhóm khách qua tất cả mode trước lần nghiệm thu và chạy lại toàn bộ, giữ nguyên các vector đã đăng ký và báo kết quả bản cuối.
