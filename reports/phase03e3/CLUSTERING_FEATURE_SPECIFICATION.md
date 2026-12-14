# Đặc tả đặc trưng

| Nhóm | Đặc trưng nguồn và đơn vị |
|---|---|
| A | Giờ xuất phát ban đầu, mã hóa sin/cos với chu kỳ 86.400 giây. Chiều dài tuyến gốc từ tổng chiều dài cạnh (m), loại phương tiện one-hot, bin cao điểm theo lịch fixture và độ linh hoạt tổng hợp 0/10/15/30 phút. |
| B | Tổng lượt rời cạnh vào nút theo bin, chuẩn hóa lượt/giờ khi tổng hợp. Tốc độ m/s theo thời gian xe hiện diện, tỷ trọng chờ, tương quan dạng đường cong theo bin và phần cao điểm. Bin thiếu mẫu tốc độ giữ missing. Capacity và V/C giữ null. |
| C | Lượt vào cạnh đầu đường dẫn trên mỗi bin, đơn vị thực nghiệm lượt/giờ. Dạng đường cong dùng giá trị tương đối trong sáu bin đồng bộ. Phiên bản magnitude giữ thang lưu lượng có ý nghĩa. Mất cân bằng chỉ tính cho cặp chiều đối sánh khi mẫu số dương. |

Đối chiếu tám biến gốc của A.

| Biến gốc | Quan sát hiện có |
|---|---|
| Giờ xuất phát trung bình | Timestamp gốc mỗi chuyến; trung bình cấp người chưa có. |
| Độ biến thiên giờ xuất phát | Chưa có agent nhiều chuyến. |
| Quãng đường trung bình | Chiều dài route gốc mỗi chuyến. |
| Số chuyến mỗi ngày | Chưa có chuỗi chuyến cùng người. |
| Phương thức chính | Loại xe mỗi chuyến; chủ đạo cấp người chưa đo. |
| Tỷ lệ đi cao điểm | Cờ peak của từng chuyến. |
| Sẵn sàng dời giờ | Flex minutes do fixture định nghĩa; willingness chưa đo. |
| Sẵn sàng đổi phương thức | Chưa có. |

Metadata ID, seed, time window và lớp provenance bị loại khỏi vector đầu vào. Tách mọi kết quả đến nơi, thay đổi giờ thực tế, delay, accepted và draw compliance. Dù B có 660 dòng phụ trợ sampled queue gồm 540 dòng đủ cạnh vào, pipeline không dùng chúng cho fit. Cần thêm kịch bản để đo turning demand, phục hồi sau sự cố và độ biến động giữa ngày. Queue sampled chỉ là chỉ báo xe dừng, chưa đo mét hàng chờ.

Median, standardization, danh mục và biến hằng được xác định trên train. Biến thiếu có chỉ báo khi train có missing. Mức phương tiện chưa gặp nhận vector zero và cờ chất lượng. Robust scaling, bỏ biến và nhiễu kiểm độ nhạy. Cờ xa trung vị hơn 3×IQR không xóa mẫu. `work/datasets/*-dataset.json` là danh mục cột, đơn vị và provenance cụ thể.
