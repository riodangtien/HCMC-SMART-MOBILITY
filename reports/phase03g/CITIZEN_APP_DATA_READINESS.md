# Citizen App và VNeID Mobility nghiên cứu

Dữ liệu prototype gắn nhãn mô phỏng nghiên cứu. Tên nhận diện và icon trường dùng thiết kế gốc của nhóm. Mỗi payload thừa kế schema_version, scope, run/clock, nguồn, chất lượng và lý do unavailable.

| Hình | Contract hoặc màn hình | Có sẵn | Còn thiếu / xử lý |
|---|---|---|---|
| 5.6 | Mock login và consent | CMS domain hỗ trợ consent/revoke/TTL bằng claim synthetic | Dự kiến `mock_session_id, scopes, consent_state, expiry_s`; không gọi VNeID |
| 5.7 | Trang chủ | Run context, route/departure đã ghi | Chuyến thường lệ do người dùng nhập giả định, chưa tự ghi vị trí |
| 5.8 | Route alternatives và departure | Graph legal routes; original/applied departure, ETA điểm chưa hiệu chuẩn, reason/fallback | `option_id, path, query_s, eta_s, interval=null, emissions=null`; thẻ Ổn định nhất và Xanh nhất unavailable khi thiếu bằng chứng |
| 5.9 | Dẫn đường và lane state | Fixture lane/profile, warning, readback | Chưa dẫn đường thật; thao tác khóa khi trạng thái chạy trong prototype; không hiển thị V2 DPLA |
| 5.10 | Đa phương thức | Vehicle mode synthetic trong cohort | Router bus/metro/walk và GTFS BLOCKED |
| 5.11 | Cảnh báo | Fixture safety events | Dữ liệu hiện trường và ETA phục hồi thiếu; alert chỉ một run, có t, status, severity nguồn |
| 5.12 | CMS chuyến | Tier/reason và tổng hợp nghiên cứu trong fixture | Không số điểm cá nhân, reward history, danh sách xếp hạng. Chỉ xem claim mô phỏng cho chuyến hiện tại. |
| 5.13 | Quyền riêng tư | Payload allowlist và mock claim lifecycle | Màn hình scope/retention, revoke/delete mock và event đã lọc |
| 5.14 | Accessibility | Thiết kế cho text size, tương phản, screen reader, reduce motion, mục tiêu vùng chạm theo nguồn | Nhãn không chỉ bằng màu, kiểm thử voice và focus với người tham gia đã đồng thuận |
| 5.15 | Phản ánh sự cố | Form dự kiến `event_type, mock_edge, sim_time_s, ticket_state` | Không upload ảnh thật, vị trí gốc hoặc định danh |

Loading/error/empty hiện rõ từng thẻ, fallback cho guest theo scope và nút hủy consent. Nội dung raw theo chuyến nằm trong môi trường nghiên cứu, màn hình đọc projection. [Hợp đồng sự kiện](UNIFIED_DATA_CONTRACT.md)
