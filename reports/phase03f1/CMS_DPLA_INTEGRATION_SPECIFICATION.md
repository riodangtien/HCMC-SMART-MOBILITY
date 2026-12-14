# Điểm nối dự kiến giữa CMS và DPLA

03F.1 chỉ bàn giao descriptor simulation gồm policy version, synthetic trip scope có TTL, giải thích, level tham chiếu và trạng thái unresolved. Tương lai, nghiên cứu DPLA cần aggregate theo hướng, window, network và lane. Ước lượng tỷ lệ người P0–P2 cần tổng người đủ coverage làm mẫu số cùng thời gian. Thử missingness sensitivity và include trips chưa phân cấp trong mẫu số thích hợp. Phân tích riêng dữ liệu của khách và xe không tham gia. Không nhận cluster ID hoặc dùng số xe thay số người.

Broker thiết kế sau này chỉ đọc các kết quả được duyệt, kiểm fresh TTL, demand/capacity hợp lệ và safety envelope trước khi simulator có thể cân nhắc hành động. Unresolved/stale → không đề xuất chuyển làn. Không có mã DPLA hoặc dây nối điều khiển ở Phase 03F.1. Chốt quyền retry/rollback và safe return khi đăng ký 03F.2.
