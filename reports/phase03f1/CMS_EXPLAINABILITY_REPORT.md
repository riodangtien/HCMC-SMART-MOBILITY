# Giải thích quyết định

Decision JSON chứa trip scope, policy/status, normalized value, weight, weighted contributions, raw/display score, khoảng nếu thiếu, ngưỡng/ma trận/các variant, expiry, trạng thái từng claim và reason code. Lý do tiếng Việt lấy trực tiếp từ trace và tên mode trong allowlist. Ví dụ SUSTAINABLE_MODE của bus mang 20 điểm theo reference khi M=1. Câu nói về dữ liệu thiếu nêu đúng thành phần. Xung đột giữa hai nguồn có code và kết quả tách biệt để reviewer thấy.

Chỉ công bố trace của chuyến hiện tại trong Citizen contract, không xuất claim ID hoặc tài liệu chứng minh. Dashboard dùng tổng hợp. Mọi response giữ cờ review_required và basic planning. Khi thu hồi, hợp đồng Citizen không còn current_trip.
