# Kiểm tra bảo toàn lịch và nhu cầu

Mỗi run lưu `original.rou.xml`, `demand.rou.xml` đã điều chỉnh và `schedule-decisions.jsonl`. Verifier kiểm set Trip ID, số chuyến, OD, toàn bộ thông số vType, attributes và stops, tính hợp lệ của tuyến, giới hạn giờ, fixed schedule, cùng tính đúng của ablation. Chỉ mode cho phép và status accepted được sửa trường route/depart. Route mới được thêm vào bảng định nghĩa theo hash, không tái sử dụng trái nghĩa. Sau điều chỉnh, sắp xếp xe theo giờ và ID.

Cùng một XML gốc giữa arms để ghép lớp, OD và lịch. Thời hạn mỗi mạng là 7.800 s fixture, 8.400 s Văn Thánh. Verifier yêu cầu ít nhất 900 s clearance sau giờ cuối cho phép. Chuyến ra khỏi khung gốc vẫn thuộc cohort. Máy chạy tới khi không còn xe hoặc đến cutoff chung, giữ chưa chèn và đang đi khi dừng. Hiệu ứng của thời gian đến so lịch gốc được báo riêng với duration tính từ giờ điều chỉnh. Chuyến dời muộn không thể biến mất khỏi mẫu số.

So hash và bảng peak mặc dù schedule khác nhau giữa mode. Phép kiểm xóa/đổi Trip ID trong test bị từ chối. Test tái lập đối chiếu XML, decisions đã bỏ latency, trips, events, queue, edge và network series.
