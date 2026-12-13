# Các baseline định tuyến

| Policy | Hàm tối ưu và phạm vi |
|---|---|
| R0 | Tổng mét trên tuyến hợp lệ. ETA riêng theo free-flow. |
| R1 | Tổng giây free-flow, dùng tốc độ nhỏ hơn giữa road limit và vehicle max. |
| R2 | Freeze trạng thái quan trắc trước hoặc bằng thời điểm truy vấn, ưu tiên observed và trở về free-flow khi thiếu. |
| R3 | Cùng setup R2 và dùng HistGB hợp lệ theo cạnh/horizon; trên fixture dùng fallback. |

Các arm dùng chung departure, loại xe, route/demand đầu vào cố định, OD, graph và seed. R0 và R1 chỉ áp tuyến nếu đầu xe ở vị trí khả dụng; nếu bị chặn, giữ route đã đăng ký. R2/R3 cùng bắt đầu bằng R1 rồi mới sinh đề xuất trong hành trình. Đối chứng TĐC toàn mạng so R0↔R1, R2↔R1, R3↔R2 và độ nhạy tham gia/chấp nhận giữ policy R2. Thiếu alternate, lớp bị hạn chế và lịch dừng là các kết quả hợp lệ của thử nghiệm.
