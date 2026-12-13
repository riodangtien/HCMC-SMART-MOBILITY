# Tích hợp TraCI

Mỗi bước mô phỏng, SUMO cập nhật trạng thái rồi routing đọc snapshot. Chương trình tín hiệu là native fixed trong cả hai mạng. Router có thể khởi tạo R0/R1 khi khởi hành và xem xét adaptive theo chu kỳ 15 giây sau đó. Khi gần nút dưới 12 m, ở cạnh internal, có scheduled stop, lặp cạnh, thay đích, sai lane hoặc class, giữ tuyến đang đi.

Sau khi đề xuất có lợi ít nhất 6 s, cần cả participation và compliance. Cooldown 90 s sau update và offer; tối đa hai lần thay đổi adaptive một xe. Kiểm soát quay lại tuyến đã áp và lặp prefix. Sau setRoute, đọc lại sequence từ current edge và dừng nếu không khớp. TraCI từ chối được ghi, giữ hành trình cũ khi SUMO không chấp nhận đề xuất. Mất kết nối là fail-stop và giữ log partial; hoạt động chỉ dùng loopback SUMO.

Xem `work/verification-r1/gate.json`, manifest của socket fault, JSONL từng lượt và kiểm soát lớp/lane trong unit tests. Việc giữ tốc độ hoặc tuyến hiện hành khi không thể áp dụng là trạng thái ghi rõ, không ghi là thay tuyến thành công.
