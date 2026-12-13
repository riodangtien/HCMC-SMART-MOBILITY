# Audit mạng tín hiệu Văn Thánh V2

Mạng được khóa theo SHA-256 `76ec65afc81fc219875c07853e5c5fbd0e2a330b76f24088c1f25fb2f5392dd5`. OSM, detector XML và metadata có hash trong `gis-audit.json`. Kiểm kê 52 controller, 1 ELIGIBLE trong mô phỏng (2146838337), 51 FIXED ONLY, 0 PARTIALLY ELIGIBLE và 0 BLOCKED theo bộ phân lớp chương trình. Cổng mở rộng nhiều nút được đánh giá riêng và đang BLOCKED.

ELIGIBLE yêu cầu tập protected green hợp lệ, detector E2 trên toàn bộ lane vào, request/foe truy vết được, chương trình static có offset 0, chuỗi pha xác định và yellow đúng hướng. PARTIALLY ELIGIBLE chỉ thiếu phủ E2. FIXED ONLY giữ chương trình mô phỏng gốc nếu không đạt các điều kiện điều phối, chẳng hạn permissive green hoặc chuỗi pha không được hỗ trợ. BLOCKED dành cho xung đột protected, phạm vi junction mơ hồ, không truy được foe index, chương trình trùng hoặc pedestrian cần xác minh. CSV ghi lý do cụ thể, số link, chương trình và phạm vi cho từng TLS. Không suy diễn chất lượng phục vụ hay an toàn ở ngoài mô phỏng từ nhãn kỹ thuật này.

V2 và mọi dấu vết Phase 03D giữ nguyên. Riêng 2146838337 vận hành theo bản kiểm toán một nút, giữ yellow gốc 6 giây và không có pha all-red gốc. Các điều kiện này chỉ mô tả SUMO V2.
