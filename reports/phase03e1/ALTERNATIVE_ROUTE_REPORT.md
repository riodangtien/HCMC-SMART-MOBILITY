# Ba phương án theo Hình 5.8

Đề cương chính thức quyết định phạm vi; báo cáo chi tiết mục 5.5, P770–P775 dùng để đối chiếu dữ liệu thẻ. Lộ trình giờ khởi hành là một mốc sau.

- **Nhanh nhất** chọn ETA nhỏ nhất trong tập hợp ứng viên hợp lệ đã tìm. Với R0, policy ưu tiên chiều dài và vẫn hiển thị thông tin thẻ ETA riêng.
- **Ổn định nhất — BLOCKED.** Chưa hiệu chuẩn phân phối bất định ở cấp hành trình và chưa có coverage interval theo tải. Trả null cho uncertainty, không tạo khoảng tùy tiện.
- **Xanh nhất — PROXY.** Dùng tuyến ngắn nhất (m) trong tập ứng viên. Không ước lượng hay tuyên bố giảm CO₂. Hợp đồng cho phép hai thẻ hợp lệ tham chiếu cùng route ID.

Fixture origin→exit có hai tuyến hợp lệ nhưng khi đóng short-in chỉ còn tuyến long. Nếu cả hai nhánh bị đóng thì trả UNREACHABLE. Demo ghi timestamp, edge costs, graph, model nếu được dùng, data class và cảnh báo fallback.
