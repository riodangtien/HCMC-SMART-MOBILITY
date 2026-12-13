# Đề xuất Phase 03E

**Chờ nghiệm thu 03D và phê duyệt Phase 03E.** Ưu tiên chốt scope GVHD và mô hình hoá thêm các junction có hai nhóm xanh thực sự, controlled crossing và detector hợp lệ. Mở dần một node đã audit → cụm 3–7 → thử hành lang khi mỗi node có chương trình fallback, conflict matrix, thông tin storage và kiểm thử actual lights theo phiên bản.

1. Trước mở cụm, chốt số liệu có nguồn về nhóm rẽ, headway và pha en-route, có phép đo công bằng. Giữ các 51 nút hiện chưa đạt audit trong fixed.
2. Thiết kế factorial có nhiều seed trong từng tổ hợp profile/load, định nghĩa KPI toàn cohort và tiêu chí dừng. Tách hiệu ứng tải khỏi khung giờ. Đăng ký seed ngoài tập điều khiển và phần forecast holdout đã công bố.
3. Đối chiếu live closed-minute với meanData, đo drift sau khi áp dụng S1 và xác định tiêu chí bỏ prediction khi không còn miền hỗ trợ.
4. Bổ sung hợp đồng scenario/replay versioned và công cụ kiểm checksum cho dữ liệu trước khi làm giao diện offline. Kiểm quyền nguồn và privacy trước dữ liệu quan sát.
5. Chốt kế hoạch thiết kế thử nghiệm S2 nếu được duyệt riêng. Phase 03F sau đó mới xem xét ưu tiên buýt/cấp cứu, fairness bound, quyền và chiến lược fallback.

Các phụ thuộc gồm xác minh Văn Thánh J1–J7, phương pháp thu thập hợp lệ, có cấu hình pha/clearance được duyệt và phương pháp đánh giá tác động. Chưa có xác nhận triển khai ngoài mô phỏng. [Giới hạn](REMAINING_BLOCKERS.md)
