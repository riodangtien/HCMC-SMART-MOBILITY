# Registry policy nghiên cứu

| Policy | Giải kích hoạt | Trạng thái |
|---|---|---|
| DPLA_RESEARCH_REFERENCE_V1 | Giữ (V/C hiện thời <0,70 hoặc tỷ lệ người ưu tiên <8%) đủ 600 giây. | REFERENCE_RESEARCH_ONLY |
| DPLA_RESEARCH_REFERENCE_V1_RATIO_HELD | V/C <0,70 có thể bắt đầu cảnh báo ngay; tỷ lệ <8% cần 600 giây. | REFERENCE_RESEARCH_ONLY |

Cả hai dùng ≥3 làn mỗi chiều, dự báo V/C >0,85, người P0–P2 ≥12%, warning mỗi chiều ≥180 giây và đủ an toàn. Hai cách đọc giữ từ BC `3.5.3/Sơ đồ 3.6 và D5-10. Registry khóa TTL, cửa 120 giây, forecast refresh 60 giây, 95 giây clearing và ngân sách recovery 400 giây. High-threshold experiment dùng >1,10 và ≥22% với scope riêng. Không có APPROVED. Tách từ cấp và tín hiệu theo mock operator, không có đảo chiều.
