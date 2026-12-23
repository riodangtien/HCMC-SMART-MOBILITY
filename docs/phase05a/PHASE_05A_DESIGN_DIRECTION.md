# Định hướng thiết kế

Dùng dải làn chạy xuyên suốt các ví dụ ở Preview để làm rõ trạng thái đường, làn ưu tiên và điểm cần chú ý. Xe máy có hình riêng, chiếm vai trò chính trong iconography. Bus, metro, xe đạp, cấp cứu và các vai trò khác giữ tín hiệu nhận diện riêng. Khung tối cho môi trường điều hành, nền sáng cho báo cáo và nguyên mẫu di động. Bề mặt dùng phong cách Soft UI (mặt nổi, vùng lõm, một nguồn sáng) theo lựa chọn của chủ dự án ngày 2026-12-15; tín hiệu giao thông và ưu tiên vẫn phẳng, đủ tương phản ([phụ lục](PHASE_05A_SOFT_UI_ADDENDUM.md)).

- **Nhìn nhanh, đọc được bằng nhiều cách.** Dải đường có nhịp nét, nhãn và màu. Badge ưu tiên luôn có P-code và tên, P4 giữ nhãn chữ riêng. Các nhóm cảnh báo, AI, trạng thái giao thông và ưu tiên có nhãn khác nhau.
- **Có người quyết định.** Thẻ AI có lý do, nguồn, thời điểm và mức tin cậy nếu nguồn cung cấp. Tắt hành động thực tế hoặc nút thao tác khi dữ liệu thiếu, khi lái xe hay khi tính năng bị chặn.
- **Đọc đúng nguồn.** Giá trị chưa biết hiển thị dấu gạch hoặc nhãn. Các ví dụ màn hình là DEMO. Khi kết nối ở phase sau, LIVE SIMULATION và RECORDED REPLAY giữ nhãn và phạm vi mạng, thời điểm và độ phủ.
- **Quyền riêng tư theo chuyến.** Mock login không dùng nhận diện chính thức. CMS mô tả hành trình và lý do với nguồn phù hợp, không tạo hồ sơ xếp hạng cá nhân.

Anh Minh cần nhìn làn nhanh ở trạng thái an toàn, chị Lan cần đánh giá lệch giờ và tiếp tục tuyến, bác Hùng cần chữ lớn và đọc thành tiếng, Ngọc cần phân biệt các chặng xe máy, metro và đi bộ. Persona dùng để thiết kế tác vụ và kiểm thử tĩnh đã xin phép. Điểm SUS trong báo cáo gốc không phải dữ liệu thử mới.

Nguồn BC Ch. 5.1, 5.4–5.9, ĐC phần nguyên mẫu và kiểm thử. [Kiểm toán nguồn](PHASE_05A_SOURCE_AUDIT.md)
