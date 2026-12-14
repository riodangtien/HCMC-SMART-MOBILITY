# Data projections cho mười màn hình Citizen App

`GET /v1/citizen/{1..10}` mô tả trạng thái và link service. Theo Hình 5.6–5.15, (1) mock login/consent, (2) trang chủ catalog, (3) route và departure, (4) dẫn đường mô phỏng qua sự kiện, (5) đa phương thức UNAVAILABLE, (6) synthetic safety alerts, (7) CMS nghiên cứu tổng hợp, (8) quyền riêng tư và revoke, (9) accessibility contract, (10) tiếp nhận phản ánh giả lập deferred. Endpoint tạo sự cố không có trong Phase 04, API trả trạng thái giúp thiết kế empty/degraded.

Project chỉ phục vụ dữ liệu nghiên cứu giả lập. Route không dùng GPS thật. ETA interval, thẻ ổn định nhất và phát thải không được hiển thị như tính năng hoàn chỉnh. Client sau phải ánh xạ loading, empty, error, offline và unavailable bằng cả text/icon. Có annotation giảm chuyển động và yêu cầu label. Chưa triển khai VNeID, dẫn đường công cộng hoặc ứng dụng hoàn chỉnh.
