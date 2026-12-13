# Giao thức pilot ghép cặp

Prereg tại commit `3193b24` trước phát triển pilot. Development seed 85101, 48 chuyến cho mỗi mạng. Pilot độc lập seed 85111 và 85112. Fixture 160/360 với cùng luật sinh nhu cầu, khoảng 25% nhánh cross synthetic; V2 120/360, profile afternoon, các cohort OD phát sinh từ mạng đã khóa. Không gộp hai mạng để suy luận. Cutoff lần lượt 1100 s và 4500 s.

Mỗi ô dùng R0, R1, R2 (75%, 50%), R3 (75%, 50%) và R2 (100%, 100%). 4 cohort mỗi mạng × 5 arms. Ghi và xác minh demand SHA, OD/kind/depart từng chuyến. Signals mặc định; không đổi giờ xuất phát. Tách development, independent, replica và lỗi socket. Báo route concentration, upstream/downstream queue samples, throughput, person-delay theo occupancy synthetic, độ dài detour, P95 và completion.

Thước đo chính là thời gian toàn cohort cắt tại cutoff và tỷ lệ hoàn thành; báo KPI chỉ trên completed riêng. Nghĩa của time lower bound bắt nguồn từ chuyến censored. Báo khác biệt theo seed, giới hạn mẫu và không đặt kiểm định suy luận từ các hàng giây/cạnh. Không chạy lô 120 chính thức.
