# Fairness và quyền lựa chọn

Nhóm fixed_school, fixed_work là nhãn tổng hợp gán từ ID chuyến; không có lịch học, nơi làm hoặc dữ liệu người tham gia thật. Với hai seed fixture, D3 giữ nguyên giờ của toàn bộ 211 chuyến không linh hoạt. So với D0, **12/211 chuyến** thuộc hai nhóm này có chi phí tổng quát cao hơn dù mean fixture giảm. Trong 180 chuyến không tham gia có 10 chuyến xấu hơn. Tại V2 có 12/90 chuyến fixed có chi phí cao hơn D0, dù không bị đổi giờ. Cùng một người không tham gia vẫn có thể chịu tác động từ luồng của người khác trong mô phỏng.

| Nhóm mô tả | Tiêu chí đọc kết quả |
|---|---|
| Fixed school/work | Giờ giữ nguyên; so giờ đến, generalized cost và person-delay với cặp D0 theo ID |
| Flexible | Báo tỷ lệ đổi giờ, minutes shift và giờ đến mong muốn nếu có |
| Accepted, declined, no_offer | Ghép cùng OD/class/schedule, giữ khác biệt lựa chọn do đề xuất |
| Nonparticipant | Báo ngoại tác toàn mạng dù không có đề xuất |
| Xe máy, ô tô, buýt, cấp cứu | Occupancy synthetic và mẫu số từng lớp; cảnh giác nhóm ít chuyến |

Không đặt biên non-inferiority khi chưa duyệt. Không rút kết luận công bằng toàn tuyến từ việc giữ nguyên giờ. Không có cơ chế xếp hạng cá nhân, CMS hoặc xử lý ưu tiên theo thông tin nhạy cảm. Bảng `work/evaluation/paired-fairness.csv` ghi từng lớp và số tốt hơn/xấu hơn, `fairness.csv` ghi trung bình và person-delay. Giá trị hậu nghiệm của nhóm nhận/từ chối không phải hiệu ứng nhân quả theo nhóm.
