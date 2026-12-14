# Synthetic Claims v1

| Claim | Giá trị nghiên cứu | Nguồn fixture |
|---|---|---|
| urgency | routine, scheduled_care, emergency_transport | mock-scenario |
| occupancy | Số nguyên người, kiểm so với capacity synthetic | mock-scenario |
| mode | Enum loại xe, đối chiếu loại/phương thức | mock-operator |
| accessibility | Boolean đủ điều kiện theo chuyến | mock-scenario |
| response | accepted, declined, no_offer, fixed_schedule | mock-scenario |
| emergency_duty | Boolean đang làm nhiệm vụ | mock-operator |

Mỗi claim có ID, trip scope, giá trị, trạng thái, issuer, revoked, giờ cấp/giờ hết hạn và class SYNTHETIC. Tính tại `issued_s ≤ t < expires_s`. Hai claim cùng loại có giá trị hợp lệ khác nhau hoặc cờ conflict đang hiệu lực làm claim không sử dụng được. Nếu có claim mới hợp lệ, claim cũ hết hạn không ghi đè. Claim bằng TRUE của nhiệm vụ cần đúng loại khẩn cấp. `VERIFIED_SYNTHETIC` là trạng thái fixture. Xác minh thật nằm ngoài mốc.

Resolve phân biệt MISSING, UNVERIFIED, EXPIRED, REVOKED, CONFLICTING. Dữ liệu thiếu không thay bằng zero. Correction dùng issuer mock-review và không sửa cờ nhiệm vụ.
