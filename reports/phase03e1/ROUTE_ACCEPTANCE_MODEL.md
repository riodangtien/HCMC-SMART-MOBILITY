# Tham gia và chấp nhận lộ trình

Mỗi ID chuyến tổng hợp và seed được ánh xạ vào hai số đều từ SHA-256 với nhãn khác nhau. Participation chọn cohort, compliance chọn hành vi khi có gợi ý đạt điều kiện. Cohort dưới mức p nhỏ là tập con của p lớn với cùng seed. Kịch bản thấp giữ p=75%, c=50%; nhánh độ nhạy dùng p=c=100%; baseline p=c=0. Chỉ so những mức đã đăng ký.

Mỗi chuyến ghi participant, trạng thái không có offer, declined, accepted và update thực. Tỷ lệ acceptance chọn mẫu từ các chuyến đủ điều kiện, không được suy từ tỷ lệ c cố định, vì eligibility đổi theo traffic và topology. Một xe có thể nhận nhiều gợi ý có giãn cách. Các nhóm không phát sinh từ hồ sơ người dùng hay nghề nghiệp. Tỷ lệ 58,6% từ nguồn báo cáo không được dùng làm dữ liệu thật hay tham số của pilot.

Đối chiếu nhóm accepted/declined/nonparticipant hậu nghiệm chỉ mang tính mô tả theo cùng ID/OD; nhóm được xác định sau treatment và không tự loại bias chọn mẫu.
