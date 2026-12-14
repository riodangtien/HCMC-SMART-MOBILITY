# Đối chiếu CMS và DPLA

Gói 03F.1 khớp 170 tệp và 169 checksum. Tái lập 14 tệp, 139 test trước sửa, 480 ca và 2.794 claims. Reference có 82 available, 300 partial, 54 conflict, 44 unavailable. 26/38 có chênh cấp, và F=0 cho 198 ca đủ. Nhóm fixed 0/118 theo reference, 47/118 khi F=0. Nguồn `phase03f1-intake.json`. Các thống kê này ghi về fixture 03F.1.

Giữ bốn cách đọc threshold-only, context-only, context override và conservative unresolved. Dùng context override làm arm nghiên cứu đăng ký trước; các cách khác và no-F có lượt độ nhạy riêng. Giữ cả 03F.1 registry và TTL. P0 theo claim nhiệm vụ synthetic của operator, tách urgency/U. Khách có thông tin bus từ operator mock, không có điểm người. Với thiếu/hết hạn/mâu thuẫn giữ unresolved và các làn thường. Không nhận cluster ID hay dữ liệu nhạy cảm.

Máy mô phỏng dùng vClass bus, emergency và hov để mã hóa eligibility hợp lệ của fixture. Bản sao vType bình thường giữ dimensions, tốc độ và gia tốc cùng loại, nhưng class là coach/delivery/passenger tương ứng. Mọi arm dùng cùng cohort và class nền theo cùng fixture; CMS thực sự cấp dữ liệu cho observer chỉ ở S3 và audit ở S3-DPLA-OFF. D5-08 đến D5-11 còn chờ GVHD. ROU-06 và ROU-10 vẫn BLOCKED.
