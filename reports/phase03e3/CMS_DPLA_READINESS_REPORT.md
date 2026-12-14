# Điều kiện mở CMS và DPLA

| Hạng mục | Nền tảng hiện có | Thiếu để mở |
|---|---|---|
| 03F.1 CMS theo chuyến mô phỏng | D0/S1/S2, trace tuyến và giờ, contract tách hồ sơ người. | GVHD duyệt nghĩa U/O/M/A/F, trọng số, normalized clamp, dữ liệu thiếu, làm tròn, threshold/tie, ưu tiên ngữ cảnh/P0 và phân xử xung đột. Claims synthetic, TTL, explain/appeal mock, hết hạn sau chuyến. |
| 03F.2 DPLA mô phỏng | Registry tuyến có hướng, lịch sử controller, kiểm route và phân nhóm. | ≥3 làn cùng chiều, V/C H15 và capacity hợp lệ, mẫu số người và occupancy, tỷ lệ P0–P2, kiểm topology/safety và duyệt trigger, deactivation/arbitration, clearing/stale-data. |
| Đánh giá công bằng | Baseline pair, route/departure trace và hướng/loại xe. | Biên không thua kém đăng ký trước cho nhóm không ưu tiên, all-scheduled, hỗ trợ mẫu và CI theo run; S3–S2, S3–S0. |

Yêu cầu DPLA gốc BC `3.5.3/Sơ đồ 3.6 gồm ≥3 làn/chiều, V/C H15 >0,85, ≥12% P0–P2, cảnh báo 180 giây, clearing, active, return và fallback. Các giá trị là đặc tả tham chiếu cần phê duyệt và phải có mẫu số đúng. Không suy V/C từ speed proxy. CMS và DPLA ở cổng thiết kế. Các cụm chỉ giúp lấy mẫu kịch bản và hiểu độ phủ. D5-08 và D5-10 ghi phân xử đặc tả. Track A định nghĩa câu hỏi/đánh giá UX trong `research/track-a/phase03e3/CLUSTERING_ANALYSIS_PROTOCOL.md`.
