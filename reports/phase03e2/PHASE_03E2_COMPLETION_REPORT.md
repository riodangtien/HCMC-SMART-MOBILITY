# Nghiệm thu kỹ thuật Phase 03E.2

**Đã hoàn thành gợi ý giờ xuất phát và tích hợp với Smart Routing trong SUMO.** Giữ nguyên giờ là phương án hợp lệ. Khi có đồng thuận, engine duyệt giờ trong cửa sổ, so ETA và chi phí đổi lịch, chọn cùng hoặc đổi tuyến hợp lệ rồi tạo file demand mới. Kiểm tra độc lập giữ Trip ID, OD, số lượng, lớp xe, stops, khung và cohort.

- **Pilot native-fixed:** 16/16 lượt độc lập, 78/78 hồi quy trước thay đổi và 87/87 cuối. Không ghi nhận collision hoặc teleport trong pilot chính.
- **Fixture:** D3 giảm trung bình 344,83 giây tương đương chi phí tổng quát/chuyến so với D0. Riêng D2 giảm 176,56 giây, cho phép tách đóng góp giờ và tuyến. Phân tích độ nhạy giữ trường hợp đỉnh thứ cấp tăng từ 12 lên 17 chuyến/5 phút.
- **Văn Thánh V2:** D2 không đề xuất đổi giờ cho cohort vì không đủ bằng chứng. D3 đổi tuyến một chuyến mỗi seed và chi phí trung bình cao hơn D0 0,26 giây/chuyến. Hai cặp S1, một tại site V2 2146838337 và một trên fixture, qua kiểm tra tín hiệu trong phạm vi một site mỗi mạng.
- **Fairness:** Không dịch giờ nhóm fixed. Trên fixture, 12/211 chuyến fixed vẫn có chi phí cao hơn trong cặp D3–D0. Kết quả toàn mạng và hỗ trợ nhóm cần được đánh giá riêng.
- **Giới hạn:** D4 BLOCKED, calibration 90% chưa đủ run độc lập, nên thẻ ổn định chưa được nghiệm thu. S2 toàn hành lang Văn Thánh tiếp tục BLOCKED. Track A giữ dạng chuẩn bị, chưa có dữ liệu người thật.

Đã cập nhật ma trận 111 yêu cầu, catalog/replay v4, Citizen App contract và demo CLI. Báo cáo giữ nguồn gốc dữ liệu, kết quả bất lợi, số liệu gián đoạn và các giả định synthetic. Phase 03E.3 mới ở kế hoạch chờ phê duyệt.
