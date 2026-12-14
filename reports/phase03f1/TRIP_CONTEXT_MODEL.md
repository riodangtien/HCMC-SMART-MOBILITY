# Trip Context v1

Input đóng theo `cms-research-contract-v1.json` và dataclass frozen. Có `trip_id` và `scenario_id` với namespace synthetic, loại xe/phương thức, occupancy nullable, giờ đi ban đầu, route token synthetic, context và response. Có consent, state, created/expiration theo đồng hồ mô phỏng, version chính sách và provenance. Claims có clock độc lập và cùng trip scope. Flag đường tránh ngập và giờ trong ngày là giả định fixture cho hai ô có điều kiện.

Route là danh sách ID biên mock; các thí nghiệm lịch sử qua adapter chỉ đọc cohort đã khóa. Kiểm phạm vi claim, ID trùng, kiểu thật của bool/int, chronology, enum và range. Occupancy báo invalid ở evaluation để giữ trace dữ liệu lỗi. Xử lý unknown mode và context bằng trạng thái bất định. Schema chặn key dư như account, địa chỉ hoặc cluster. Mỗi session chỉ có một trip, dùng thử lại ca mẫu qua session độc lập.
