# Bàn giao sang Figma

Tích hợp Figma ở phiên này là BLOCKED. Không có kết nối hoặc file Figma được tạo. Bộ SVG, bảng màu JSON và CSS là đầu vào chuyển giao. Tệp `figma-color-import.json` là tập màu, cần ánh xạ thủ công hoặc importer tương thích đã được cấp quyền. File token đầy đủ lưu cả typography, layout, motion và accessibility.

| Page | Nội dung |
|---|---|
| 00 – Cover | Tên đề tài, Phase 05A, mốc phiên bản |
| 01 – Design Principles | Người dùng, nguồn dữ liệu, an toàn |
| 02 – Color System | Brand, semantic, traffic riêng priority, light/dark |
| 03 – Typography | App, Wall, số, glyph Việt |
| 04 – Iconography | Sáu nhóm, 24 px, Outline/Filled, nhãn đề xuất |
| 05 – Design Tokens | Variable collections |
| 06 – Core Components | Trạng thái và ví dụ dữ liệu |
| 07 – Layout System | Wall 12 cột và Mobile 4 cột |
| 08 – Motion Guidelines | Trigger, token thời lượng và Reduced Motion |
| 09 – Accessibility | Keyboard, focus, nét/hình/nhãn, cỡ chữ và vùng chạm |
| 10 – Screen Requirements | D1–D5, C1–C10 và giới hạn API |

Tạo collections Brand, Semantics, Traffic, Priority, Dimensions, Motion. Semantic có hai mode Light/Dark, tham chiếu palette gốc khi phù hợp. Tạo text styles App và Wall, số liệu 500. Dùng component sets theo `Button/Primary`, `Icon/Vehicle/Motorbike` và props `State`, `Variant`, `Size`. Auto Layout ưu tiên Hug cho nhãn, Fill cho khối dữ liệu, min-size vùng chạm. Kiểm riêng nhãn dài bằng tiếng Việt, state disabled và lock trước khi publish library nội bộ.

[Token JSON](PHASE_05A_DESIGN_TOKENS.json) · [Bảng màu nhập](../../apps/design-system/figma-color-import.json) · [Hướng dẫn Preview](../../apps/design-system/guide.html)
