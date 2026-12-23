# Kết quả QA Phase 05A

Chrome Headless 159 trên Windows kiểm trang mở từ `file://`. Ghi nhận 29 kiểm tra, 13 ảnh, 0 lỗi JavaScript và 0 request HTTP(S)/WebSocket phát sinh từ trang. Kiểm thứ tự focus đầu trang, link bỏ qua, đổi theme, đổi CVD, ảnh outline/filled, bảy biến thể của 46 mẫu, nút khóa khi loading/disabled, khóa khi di chuyển, phần chữ lớn và reduced motion. Thu âm giọng Việt chưa kiểm được vì không có voice cục bộ.

Kiểm tĩnh dùng FontTools, XML, và dữ liệu token sinh ra từ JSON. 96 SVG có viewBox 24, vùng an toàn 2 px kể cả stroke, stroke 2 px bo đầu và mối nối, nền outline rỗng. 48 khái niệm gồm 33 nguồn/15 đề xuất, sáu hàng tám. 30 cặp màu đạt ngưỡng (từ token v1.1.0 Soft UI). Bốn tệp font chứa đủ mẫu chữ và số kiểm tra. Re-run script sinh asset trước khi chạy kiểm tĩnh để giữ CSS, palette và danh mục cùng phiên bản.

Chạy toàn bộ suite repo cho kết quả 229 PASS, 1 cảnh báo deprecation của FastAPI TestClient/Starlette.

Kiểm mắt ảnh light/dark, icon và bố cục hẹp ở Windows. Vòng QA phát hiện outline SVG kế thừa fill đen, sửa generator để khai báo fill rỗng, kiểm lại SVG và chụp lại Chromium. Biến thể của các thẻ dùng dữ liệu DEMO hoặc nhãn chưa khả dụng, không đo hiệu quả AI hay kiểm tích hợp endpoint trong Preview.

| Tệp | Kiểm được |
|---|---|
| `preview-light.png`, `preview-dark.png` | Bố cục tổng quan, font Việt và hai theme |
| `color-board.png`, `color-board-dark.png`, `color-blindness.png` | Bảng màu, hai thang, kiểm bằng dạng/nét/nhãn |
| `typography-board.png` | Hai quy mô chữ |
| `icon-preview.png`, `icon-preview-filled.png`, `motorbike-grid.png` | Lưới và hình dựng xe máy |
| `component-preview.png` | Các thẻ dữ liệu và điều khiển |
| `accessibility-mobile.png`, `accessibility-200.png` | Khóa di chuyển, chữ lớn và chiều rộng |
| `guide.png` | Hướng dẫn mở, nguồn và ghi chú |
| `static-verification.json`, `browser-verification.json`, `regression.log` | Log kiểm thử và thống kê |

Ảnh và log nằm trong `evidence/phase05a/PHASE_05A_EVIDENCE.zip`. Xem [phạm vi trợ năng](PHASE_05A_ACCESSIBILITY_REPORT.md) và [hạng mục chờ](PHASE_05A_REMAINING_BLOCKERS.md).
