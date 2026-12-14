# Consent và kiểm tra quyền riêng tư

Scopes schedule, priority, accessibility có TTL riêng không vượt quá session. `POST /v1/mock/consents/revoke` xóa scopes, logout thu hồi session. Hết hạn purge khi truy cập/tạo session, trạng thái guest vẫn truy cập chức năng mô phỏng phù hợp. Consent giả lập chỉ sử dụng để bật thử đề xuất giờ, CMS engine trong fixture giữ nguyên quy tắc resolve conflict, expiration và purge theo chuyến.

Projections không lộ alias, token hoặc claims thô ngoài endpoint session của chính cookie. Export lọc manifest/KPI/safety, tổng hợp theo group, SQLite và cookies không nằm trong evidence ZIP. Log không ghi body request hoặc raw validation input. Privacy tests kiểm strict unknown fields, cookie flag, session hash, revoke/purge và mô phỏng guest. Đây là phạm vi kiểm thử kỹ thuật, chưa thẩm định pháp lý.
