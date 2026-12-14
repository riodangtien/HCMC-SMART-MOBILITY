# Mock identity

`POST /v1/mock/sessions` sinh alias synthetic ngẫu nhiên và cookie HttpOnly, SameSite Strict. JSON chỉ có mode, alias, expiry và scopes. Server lưu SHA-256 session token, không lưu plain cookie. Session TTL tối đa một giờ, tối đa 128 session chưa hết hạn. `GET /v1/mock/session` trả GUEST nếu không có cookie. Logout xóa session và cascade consent. Token sai hoặc hết hạn trả 401, người dùng vẫn truy cập route mô phỏng bằng guest.

Mock attributes chỉ dựa vào scope giả lập cấp trong session và có timestamp. Không nhận CCCD, số điện thoại, OTP, hồ sơ cá nhân hay claim VNeID. Consent và quyền truy cập giao thông là hai ranh giới độc lập.
