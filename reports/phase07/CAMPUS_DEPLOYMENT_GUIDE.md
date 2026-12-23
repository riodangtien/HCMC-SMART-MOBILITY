# Chạy hệ thống thật trên máy chủ và mạng nội bộ trường

Phạm vi do người dùng chọn ngày 2026-12-15: dùng trên máy chủ của đề tài và các máy trong cùng mạng nội bộ, chưa đưa lên internet.

## Khởi động

| Việc | Cách làm |
|---|---|
| Chỉ dùng trên máy này | `START_BACKEND.bat`, mở `http://127.0.0.1:8000/ui/` |
| Cho máy khác trong mạng dùng | `START_LAN.bat`. Cửa sổ in địa chỉ dạng `http://192.168.x.y:8000/ui/`. Lần đầu Windows hỏi tường lửa: chọn mạng Private |
| Tạo tài khoản người điều hành | `CREATE_OPERATOR.bat`, nhập tên và mật khẩu (từ 8 ký tự) |
| Xem danh sách tài khoản | `.runtime\phase03c-dl\Scripts\python.exe -m services.backend.accounts list` |
| Tắt | `STOP_BACKEND.bat` |
| Đóng đăng ký mới | đặt biến môi trường `HCMC_REGISTRATION=0` trước khi khởi động |
| Tắt camera công khai | `HCMC_PUBLIC_CAMERAS=0` |

## Tài khoản và quyền

- Người dân tự tạo tài khoản trong Citizen App (mục Tài khoản). Mật khẩu lưu dạng băm scrypt, sai 5 lần thì khóa 5 phút.
- Người điều hành được tạo trên máy chủ bằng `CREATE_OPERATOR.bat`. Trên mạng nội bộ, chỉ người điều hành (hoặc chính máy chủ) mới chạy SUMO, hủy lượt chạy, tiếp nhận hay bỏ qua phản ánh.
- Chuyến quen của người dân lưu theo tài khoản, nên mở ở máy khác vẫn thấy.
- Phiên mock chỉ còn khi chạy riêng trên máy chủ; trên mạng nội bộ bị tắt.
- Chưa có VNeID: tích hợp cần Bộ Công an cấp phép.

## An toàn khi mở mạng nội bộ

- Chỉ nhận Host và Origin thuộc dải riêng (10/8, 172.16/12, 192.168/16, IPv6 ULA và link-local) hoặc tên máy chủ; tên miền công cộng bị từ chối (chống DNS rebinding).
- Giới hạn 240 yêu cầu mỗi phút cho từng máy.
- Cookie phiên httpOnly, SameSite=Strict. Mạng nội bộ dùng HTTP, chưa có HTTPS: không dùng mật khẩu trùng với tài khoản khác.

## Cái gì là thật, cái gì chưa

| Thật | Chưa có nguồn thật |
|---|---|
| Mô phỏng SUMO trên mạng OSM Văn Thánh và mạng thử nghiệm DPLA | Số đếm xe, thời gian đèn thật để hiệu chỉnh |
| Định tuyến, giờ đi đề xuất, dự báo H5/H15 | H30/H60, khoảng tin cậy ETA, phát thải CO₂ |
| Camera công khai của Sở Xây dựng (chỉ hiển thị) | Đếm xe từ camera (cần văn bản cho phép) |
| Tài khoản, phản ánh người dân, tiếp nhận ở D3 | Chuyển phản ánh cho cơ quan chức năng |
| Bằng chứng ZIP có checksum | Lịch metro, bãi gửi xe (C5) |

Khi hệ thống chạy, màn hình không còn số DEMO: mỗi khung hoặc có số từ nguồn ghi rõ, hoặc ghi UNAVAILABLE kèm lý do. Bản xem trước ngoại tuyến (mở file HTML trực tiếp) vẫn giữ dữ liệu minh họa có nhãn DEMO.
