# Đặc tả phân loại trạng thái giao thông

Bảng 4.10 trong báo cáo gốc định nghĩa thông thoáng, chậm và ùn tắc. Phase 03G dùng `speed_mps / speed_limit_mps` làm đại diện mô phỏng. CONGESTED khi tỷ số <0,50, SLOW khi từ 0,50 đến dưới 0,75, CLEAR từ 0,75 trở lên. Thiếu tốc độ, giới hạn không dương hoặc đầu vào không hữu hạn trả UNKNOWN. Với bài toán ML, xác suất lớn nhất dưới 0,60 cũng từ chối gán nhãn.

Nhãn hiện tại dùng cửa sổ đã đóng ở t. Candidate dự báo nhãn ở đúng t+300 giây, cùng đoạn và run. Cửa sổ nguồn thiếu lịch sử và horizon chưa khép kín không được điền bằng quan sát tương lai. Tỷ số chạy chậm có thể phản ánh đèn đỏ và loại phương tiện. Nó chưa được hiệu chuẩn theo nhãn giao thông hiện trường.

Token màu theo Ch. 5 dùng V/C và capacity có provenance riêng. Bốn dải <0,70, [0,70;0,95), [0,95;1,20), ≥1,20 tương ứng VC_FREE, VC_SLOW, VC_CONGESTED và VC_STOP. Nếu thiếu capacity đã duyệt hoặc capacity khai báo cho fixture, trả UNKNOWN. Nhãn tốc độ vẫn có thể hiển thị có nguồn.
