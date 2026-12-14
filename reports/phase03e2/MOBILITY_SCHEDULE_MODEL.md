# Mô hình lịch trình tổng hợp

Mỗi hồ sơ có Trip ID, origin/destination edge, vehicle type, giờ gốc, giờ đến mong muốn nếu có, earliest/latest và giới hạn dịch chuyển. Query giữ timestamp hiệu lực, policy, data quality, mức tham gia, đồng thuận, graph version/hash và forecast version. Seed, cơ chế draw, mức flex và tuyến gốc ghi trong manifest/journal. Thuật toán dùng route preference fastest. Module hiện giới hạn đường bộ theo vClass của graph.

Bốn cửa sổ tổng hợp 0, ±10, ±15 và ±30 phút được gán xác định từ ID/seed. Buýt có lịch cố định và các stop đã định nghĩa được giữ. Trong nhóm cố định, nhãn fixed_school và fixed_work là phân nhóm giả định để thử báo cáo; chúng không phải nghề nghiệp, trường, dữ liệu cá nhân hay phân bố đã khảo sát. Các chuyến chỉ đổi tuyến nếu policy cho phép và điều kiện tuyến đạt. Nhà riêng, nơi làm, vị trí người thật và thuộc tính nhận diện không có trong schema.

Ứng viên −30, −20, −15, −10, −5, 0, +5, +10, +15, +20 và +30 phút, loại các mục ngoài cửa sổ hoặc trước as-of, giữ giờ gốc. Giờ gốc ở quá khứ làm query báo invalid. Lịch giữ chính xác tới phần trăm giây tại biên; lỗi float của lượt development đầu được giữ trong hồ sơ và đã sửa.
