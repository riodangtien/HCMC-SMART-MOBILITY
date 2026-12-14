# P0 mô phỏng theo nhiệm vụ

Xe mô phỏng thuộc loại ambulance/fire_truck và có claim nhiệm vụ synthetic từ mock-operator còn hiệu lực mới cho P0 tham chiếu. Khi claim thiếu, hết hạn, thu hồi hoặc conflict, không phát sinh P0. Xe ngừng nhiệm vụ bình thường đi theo các kết quả nghiên cứu. Ô tô đưa người đi cấp cứu có thể U=1 và không vào nhánh P0. Điểm CMS cao hoặc thấp tự thân không làm thay đổi P0.

Fixture có 58 tình huống ground truth đang làm nhiệm vụ, 52 thuộc phiên có đồng thuận. Trong 52, ghi nhận 45 P0 tham chiếu và 7 abstain. Không có false eligible trên 428 ca ngoài mẫu số có thể hiển thị. Đây là kiểm quy tắc tổng hợp. Thiết kế giao thông và quyền pháp lý của phương tiện khẩn cấp không nằm trong lần kiểm này.
