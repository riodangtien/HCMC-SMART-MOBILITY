# Năng lực, V/C và TTI

| Đại lượng | Cách đo hay nguồn | Đơn vị và cửa sổ |
|---|---|---|
| Volume v | Đếm qua mặt cắt lane/movement theo giờ và loại xe. Fixture dùng volume vào cạnh, có thể thấp hơn nhu cầu trong hàng chờ ngoài mạng. | veh/h từ mẫu theo phút hoặc cửa sổ báo cáo |
| Saturation s | Đo dòng xả ổn định trong green với hàng chờ, tách khởi động. Fixture giả định headway 2 s nên s = 1.800 veh/h/lane. | veh/h/lane trong thời gian xanh |
| Capacity c | s × g/C, g là green hiệu dụng cho nhóm lane. Fixture dùng tỷ lệ giây green thực từ trace trên toàn lượt, chưa trừ lost time hay hiệu chỉnh làn chung. | veh/h cùng mặt cắt và cửa sổ v |
| Turning ratio | Số xe rẽ chia số tiếp cận, thu từ trajectory hoặc đếm hướng. Fixture 100% đi thẳng trên từng lane. | tỷ lệ, theo hướng và khung |
| Storage | Chiều dài lane hữu hiệu chia chiều dài xe và khoảng cách đứng; gate hiện dùng 7,5 m/xe proxy. | veh/lane |
| Composition, PCE | Ghi tỉ lệ theo loại. Chỉ dùng PCE có nguồn, phương pháp và điều kiện địa phương. Fixture dùng số xe thô, không quy đổi PCE. | tỷ lệ hoặc PCE/veh |
| Free-flow | Fixture tổng chiều dài cạnh chia giới hạn tốc độ, thiếu hiệu ứng nội nút và tăng/giảm tốc. Văn Thánh cần ước tính có kiểm chứng theo hướng/loại. | giây/route |
| TTI | Thời gian hành trình chia free-flow cùng phạm vi. Fixture báo scheduled-to-arrival TTI trên các chuyến hoàn thành. | không đơn vị |

V/C có thể cao hơn 1. Tốc độ và mật độ là biến riêng. Khi thiếu năng lực V/C Văn Thánh là UNKNOWN/null. TTI chuẩn hóa Văn Thánh cũng chưa đủ nguồn. Giá trị fixture phản ánh giả định nghiên cứu; chưa kích hoạt DPLA.
