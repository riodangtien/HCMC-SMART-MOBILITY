# Năng lực CMS và DPLA research API

| API read-only | Trả về | Phạm vi |
|---|---|---|
| `/v1/research/cms` và `/explanations` | Tổng số chuyến/tier, coverage, conflict rate, code giải thích, expiry theo đồng hồ mô phỏng | Fixture đã sealed có CMS |
| `/v1/research/cms/policies` | Phiên bản tham chiếu và trạng thái | Thiết kế chính sách chưa duyệt |
| `/v1/research/dpla`, `/states`, `/events` | Actual/proposed state, permission đã xác nhận, trigger, warning, safety, V/C source, flow ratio, reason và policy | Fixture đã sealed, cập nhật miền qua live journal |

Scope research tách khai báo, giao thông Văn Thánh V2 không nhận action DPLA. ROU-06 và ROU-10 giữ BLOCKED. CMS output không là điểm cá nhân dài hạn. Không có endpoints cấp quyền làn hay phê duyệt P0.
