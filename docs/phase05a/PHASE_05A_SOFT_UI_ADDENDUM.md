# Phụ lục Soft UI · token v1.1.0

Ngày 2026-12-15, chủ dự án chọn phong cách Soft UI cho lớp bề mặt của design system, giữ nguyên màu Bảng 5.1, cấp ưu tiên P0–P4, Be Vietnam Pro, Roboto Mono và 96 icon. Phụ lục này ghi phần thay đổi, nguồn tham chiếu và giới hạn.

## Nguồn tham chiếu

| Mục | Nội dung | Nhãn |
|---|---|---|
| Bản mẫu | `DL_SoftUI_Dashboard.zip` (Google Drive do chủ dự án cung cấp, 875 886 byte), dashboard bán hàng "Daymark Supply": `index.html`, 10 CSS, 7 JS, font Geist, ảnh sản phẩm và người mẫu | VERIFIED IN DOC (đã tải và chạy cục bộ) |
| Giấy phép | Chỉ font Geist có OFL 1.1. Phần HTML, CSS, JS và ảnh không kèm giấy phép | UNKNOWN |
| Cách dùng | Học nguyên lý thị giác (một nguồn sáng, mặt nổi/lõm, viền gradient, sáng/tối) và viết lại bằng token của dự án. Không chép mã, ảnh, icon hay font của bản mẫu vào repo | VERIFIED IN CODE |

## Thay đổi token

- `color.theme.light` và `color.theme.dark`: nền chuyển sang xám xanh lấy sắc độ từ xanh đêm #0B1B3F, thêm vai trò `well`, `primaryShade`, `faceLight`, `faceShade`, `recessLight`, `recessShade`, `edgeLight`, `edgeShade`, `highlight`, `shade`.
- `shadow`: giữ `panel`, thêm `frame`, `raised`, `control`, `controlHover`, `pressed`, `well`, `overlay`. Các giá trị bóng tham chiếu `--shade` và `--highlight` nên tự đổi theo theme.
- Màu thương hiệu, giao thông, ưu tiên, kiểu chữ, khoảng cách, bo góc, chuyển động: không đổi.

## Quy tắc dùng bề mặt

| Mức | Token | Dùng cho |
|---|---|---|
| Nền | `--canvas` | Vùng làm việc, không đặt dữ liệu trực tiếp |
| Nổi | `--shadow-raised`, `--shadow-control` | Thẻ, nút, mục điều hướng, dòng KPI |
| Lõm sâu | `--shadow-well` | Biểu đồ, danh sách, rail điều hướng, vòng KPI |
| Nhấn | `--shadow-pressed` | Ô nhập, select, công tắc, nút đang chọn |
| Lớp phủ | `--shadow-overlay` | Hộp thoại, menu, popover |

Bóng không phải tín hiệu duy nhất: mọi bề mặt có viền gradient 1 px, trạng thái chọn đổi màu chữ sang `--focus`, và chế độ `forced-colors` thay bóng bằng viền CanvasText. Bản đồ và dải làn giữ nền xanh đêm phẳng để màu giao thông không bị bóng làm lệch.

## Kiểm tra

- `python -m scripts.check_phase05a`: 30 cặp tương phản đạt ngưỡng (thấp nhất 3,61:1 cho viền điều khiển trên nền, ngưỡng UI 3:1), 96 vector, 46 thành phần, 4 font. VERIFIED IN TEST.
- Chromium (Playwright) 1440 × 900 sáng/tối và 390 × 844: không lỗi console, không tràn ngang. VERIFIED IN TEST.
- Trình đọc màn hình, thiết bị thật, người dùng: NOT VERIFIED, giữ như hạng mục chờ.

[Token JSON](PHASE_05A_DESIGN_TOKENS.json) · [Preview](../../apps/design-system/index.html#surface) · [Hạng mục chờ](PHASE_05A_REMAINING_BLOCKERS.md)
