# Danh mục yêu cầu màn hình

15 đặc tả dưới đây dùng cho Phase 05B. Góc nhìn, màu, thành phần và prompt gốc từng hình nằm trong source matrix. Trong phiên bản sản phẩm thử nghiệm, giữ nhãn DEMO, LIVE SIMULATION hoặc RECORDED REPLAY theo nguồn, kèm network scope, thời điểm và độ phủ. Hiển thị Loading, Empty, Error, Offline, Unavailable và Blocked theo nguyên nhân. Mỗi thẻ kết quả cần đơn vị và cụm nguồn.

## Dashboard

| ID và câu hỏi | Thành phần bắt buộc | Contract và khi thiếu |
|---|---|---|
| D1 · Thành phố đang ổn không? | Heatmap ~60%, KPI tốc độ, TTI, số điểm ùn tắc, sự cố đang xử lý, hàng chờ cảnh báo bên phải | /v1/dashboard/1 và bản đồ. Giới hạn theo mạng mô phỏng. Thành phố và quan sát thực địa UNAVAILABLE |
| D2 · Nút này cần can thiệp gì? | Camera và khung nhận dạng, queue theo pha, tín hiệu, gợi ý, lý do, tin cậy, Mô phỏng trước, Áp dụng | /v1/dashboard/2 và controller trace. Camera/queue live UNAVAILABLE. Áp dụng ngoài mô phỏng khóa; mô phỏng trước chỉ dùng nguồn/scenario hợp lệ |
| D3 · Làn nào ưu tiên, vì sao? | Strip map 48 trục theo nguồn, tím ưu tiên, đếm ngược, V/C dự báo, tỷ lệ ưu tiên, nhật ký | /v1/dashboard/3. DPLA fixture giữ nhãn tổng hợp; Văn Thánh BLOCKED. V/C, đếm ngược, tỷ lệ chỉ đọc dữ liệu xác minh |
| D4 · Nếu làm X thì sao? | Hai pane hiện tại/kịch bản, 3D đồng bộ khoảng 45°, timeline và KPI delta có mũi tên | /v1/dashboard/4 và replay. So sánh cùng scope, seed và tải. Hai khung 3D và Unity còn chặn; dùng trạng thái UNAVAILABLE |
| D5 · Có đạt mục tiêu không? | Nền sáng, KPI, 12 tuần, tiến độ năm, mini-map cải thiện, AI tóm tắt ba câu | /v1/dashboard/5 có KPI mô phỏng. Chuỗi tuần, mục tiêu năm, tóm tắt xác minh và hiệu quả thực địa UNAVAILABLE |

## Citizen App

| ID và tác vụ | Compose từ thư viện | Contract và khi thiếu |
|---|---|---|
| C1 · Đăng nhập và đồng thuận | Mock verification và ba công tắc có giải thích riêng cho vị trí ẩn danh, lịch trình và thuộc tính ưu tiên, chọn khách, thu hồi | /v1/citizen/1 và mock session/consent. VNeID thật, CCCD, OTP, lịch/vị trí thực nằm ngoài phạm vi |
| C2 · Trang chủ | Bản đồ nhỏ quanh hai đầu tuyến quen, thẻ hành trình và gợi ý giờ đi, ba lối tắt lớn, thời điểm cập nhật | /v1/citizen/2. Lịch trình cá nhân dùng DEMO hoặc Empty, giữ thông tin tối thiểu |
| C3 · Tuyến và giờ đi | Nhanh nhất, Ổn định nhất, Xanh nhất. Mỗi thẻ có thời gian, khoảng dao động và phát thải theo nguồn. Thanh trượt ±30 phút, lý do và thời điểm | /v1/citizen/3, routing và departure. Ổn định nhất và interval UNAVAILABLE, khoảng cách nếu có chỉ là proxy, CO₂ UNAVAILABLE |
| C4 · Làn ưu tiên | Dải làn tím, countdown cam, nền tối, chữ lớn, giải thích và cảnh báo | /v1/citizen/4 với dữ liệu mô phỏng. DPLA thật BLOCKED. Khóa nút khi chuyển động hoặc chưa xác minh đã dừng |
| C5 · Đa phương thức | Timeline xe máy → bãi gửi → metro → đi bộ, chỉ dẫn chuyển chặng | /v1/citizen/5, chuỗi chặng minh họa DEMO; chỗ gửi, lịch metro, giờ thực UNAVAILABLE |
| C6 · Cảnh báo | Ùn tắc / ngập / sự cố, loại, thời lượng và gợi ý vòng khi có nguồn | /v1/citizen/6, sự kiện tổng hợp. Hết hạn hạ trạng thái; mất nguồn thời lượng hoặc detour hiển thị Unavailable |
| C7 · CMS hành trình | Vòng điểm chuyến hiện tại, phân rã 5 cấu phần, giải thích P2, thời gian tiết kiệm và quyền phản hồi theo chuyến | /v1/citizen/7, nghiên cứu tổng hợp. Điểm chuyến và lịch sử thời gian tiết kiệm cần nguồn xác minh, thiếu thì Unavailable. Giữ mục đích và thời hạn theo chuyến |
| C8 · Quyền riêng tư | Xem dữ liệu và nhật ký, mục đích/scope, thu hồi, xác nhận xóa và kết quả | /v1/citizen/8, mock revoke. Nhật ký truy cập chi tiết và xóa toàn bộ BLOCKED. UI nêu hiệu lực theo scope |
| C9 · Chế độ tiếp cận | Chữ ≥150%, đọc thành tiếng, tương phản, giảm chuyển động, yêu cầu hỗ trợ đi khám và xác minh thuộc tính với nhãn tối giản | /v1/citizen/9 khai báo contract. Giọng cục bộ phụ thuộc thiết bị. Luồng hỗ trợ và xác minh thuộc tính chỉ minh họa mock; giữ trạng thái dừng an toàn |
| C10 · Phản ánh | Mẫu ảnh hoặc camera, chọn loại sự cố bằng icon, vị trí tự động theo nguồn, làm mờ mặt/biển số và theo dõi phản hồi | /v1/citizen/10 trả DEFERRED. Dùng vị trí DEMO và ảnh tổng hợp hoặc placeholder. Upload, xử lý ảnh, vị trí tự động và phản hồi thật còn chặn |

[Source matrix](PHASE_05A_SOURCE_REQUIREMENTS_MATRIX.csv) · [Dashboard Phase 04](../../reports/phase04/DASHBOARD_API_READINESS.md) · [Citizen Phase 04](../../reports/phase04/CITIZEN_APP_API_READINESS.md)
