# Bảo mật và quyền riêng tư

Nguồn yêu cầu chỉ dùng định danh VNeID giả lập. Giao diện demo ghi rõ trạng thái đó, dùng mã ngẫu nhiên, không xin CCCD, OTP, ảnh, QR hoặc mật khẩu thật. Hỗ trợ xem mục đích dùng dữ liệu, rút đồng thuận và xóa dữ liệu theo chính sách được duyệt. Các đường và xe fixture đều hư cấu. [ĐC `5.6; KB `5.2; LR `12](REFERENCES.md).

| Rủi ro | Kiểm soát trong nguyên mẫu |
|---|---|
| Lẫn danh tính/khảo sát/dữ liệu hành trình | Kho riêng, ID tổng hợp và metadata nguồn, log tối thiểu |
| Quyền điều phối vượt vai trò | RBAC dự kiến với công dân, điều hành viên, nhà phân tích; API chỉ điều phối môi trường mô phỏng |
| Secrets bị commit | `.env.example` không chứa bí mật, ignore tệp local, rà diff trước commit |
| Rò qua MCP | Không thêm kết nối tài khoản trong Phase 01; xác minh nguồn, phiên bản và quyền trước khi duyệt |
| Ưu tiên dựa trên đặc điểm cá nhân | Xét điều kiện chuyến đi giả lập; tách tình huống khẩn cấp theo chính sách nghiên cứu, lưu giải thích và theo dõi nhóm |

Đề cương và roadmap liệt kê tài liệu hành chính/pháp lý. Điều kiện áp dụng phụ thuộc hoạt động, dữ liệu và phê duyệt nghiên cứu, cần xác minh trước thu thập hoặc tích hợp. [Nguồn hành chính](REFERENCES.md).
