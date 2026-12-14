# Kế hoạch Phase 03F chờ phê duyệt

1. GVHD chốt quy tắc CMS chuyến, P0–P4 và các mâu thuẫn đặc tả; định nghĩa cổng riêng của DPLA, thống kê fairness và quyền của khách.
2. 03F.1 dựng lập luận và contract CMS trong mô phỏng, claims giả, TTL, expiring record, lý do, khiếu nại giả lập và fallback. So S2 baseline, kiểm replay, case thiếu, tranh chấp, ranh giới và score rounding.
3. Chỉ xem xét 03F.2 sau khi có synthetic ground truth capacity/occupancy ghi rõ và safety envelope đủ. Thiết kế fixture lane count, stale input, P0 và conflict priority, warning/clearing/return. Khóa fallback khi thiếu trigger và khả năng hủy an toàn.
4. Đăng ký riêng thiết kế S3–S2/S3–S0. Chốt giới hạn non-inferiority cho delay nhóm không ưu tiên và độ phủ, phân tích theo seed ghép cặp, replay trail và ca lỗi. Chốt điều kiện abort trước chạy.
5. Cập nhật RTM, QA và dossier trước đề nghị chuyển mốc. Dashboard, Citizen App, VNeID thật, Unity và tín hiệu thật đứng ngoài giấy phép Phase 03E.3.

Các cụm phục vụ mô tả kịch bản, độ phủ và kiểm sampling. Trạng thái và hạn chế tại [CMS/DPLA readiness](CMS_DPLA_READINESS_REPORT.md) và [Blockers](REMAINING_BLOCKERS.md).
