# Nghiệm thu Phase 03E.0 · HCMC Smart Mobility

**Điều phối ba nút tổng hợp đã kiểm thử. Mở rộng Văn Thánh V2 vẫn BLOCKED.** Kiểm toán 52 bộ điều khiển, chỉ 2146838337 đủ điều kiện kỹ thuật trong mô phỏng. Bảy điểm J1–J7 đối chiếu được với nút SUMO priority và không có controlled link trực tiếp. Mạng V2, OSM nguồn, bản nghiên cứu gốc, mô hình HistGB khóa và bằng chứng lịch sử được giữ trong phạm vi đọc. Chưa tạo Văn Thánh V3.

Pilot độc lập hoàn thành 60 lượt trên 12 bộ nhu cầu ghép cặp. Không ghi nhận vi phạm đèn thực trong pilot. Forecast-on có ảnh hưởng quan sát được đến approval và đèn tại fixture, nhưng chậm hơn forecast-off trung bình 3,746 s trên các chuyến hoàn thành. Ở tải cao có nhiều chuyến censored; cực tiểu tỷ lệ hoàn thành 60,96%. Hai cặp độc lập bổ sung trên một nút V2 xác nhận độ chính xác HistGB trên phần có nhãn mới S1, không mở rộng phạm vi suy luận. Lượt ngắt socket được kỳ vọng failed và monitor dừng đúng bước 60.

| Tiêu chí | Kết quả và bằng chứng |
|---|---|
| Regression, bảo toàn dữ liệu, traceability | 53/53 trước code và 67/67 cuối kỳ. RTM 111 IDs, ledger milestone, lock và provenance |
| GIS, site, mạng | 7 mapping, 52 inventory, một site V2, diff netconvert ancestor → fixture |
| Kiến trúc, controller và an toàn | C0–C2, một owner, gate riêng, thời lượng green, actual trace và fault |
| Kết quả bất lợi lịch sử | 7104 đối chiếu trips, lane, route dự kiến và giả thuyết, giữ nguyên dữ liệu |
| Forecast và shift | Coverage theo movement, H5/H15, shadow/persistence, V2 holdout, proposal/approval/actual/KPI |
| KPI khoa học | Capacity/V/C/TTI synthetic, thực địa unknown, person-delay và censoring |
| Thực nghiệm, fairness và tài nguyên | Prereg, paired, counterexamples, nhóm phương tiện, controller benchmark |
| Catalog, replay, demo | Phiên bản 2, checksum, CLI, manifest lịch sử đọc tương thích, tùy chọn SUMO GUI |
| Track A và Phase 03E.1 | Công cụ nghiên cứu chuẩn bị, không có kết quả người dùng, kế hoạch chờ duyệt |

Không triển khai routing, departure optimization, DPLA, CMS, backend/frontend, Unity hay hạ tầng thật. Gate 3 (5–7 nút) và Gate 4 chưa mở. Điểm dừng là nghiệm thu Phase 03E.0.

Phụ lục RTM giữ 111 ID, 58 liên kết milestone–requirement và 15 snapshot dựng lại từ các bảng trạng thái và bằng chứng từng mốc. Git có hai commit đăng ký trước, commit kỹ thuật và commit bàn giao. Snapshot theo mốc không tương ứng với 14 commit riêng.
