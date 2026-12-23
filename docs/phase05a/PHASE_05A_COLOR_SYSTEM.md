# Hệ màu

Bảng 5.1 giữ nguyên trong JSON. Bảng màu ở Preview trình bày HEX, RGB và CMYK quy đổi tham khảo từ sRGB, chưa có profile in. Từ token v1.1.0, bề mặt theo Soft UI: nền sáng #E3E8F0 với thẻ nổi #EDF1F6, nền tối #0A1530 với thẻ #14223F; bản đồ và dải làn vẫn nền xanh đêm #0B1B3F ([phụ lục Soft UI](PHASE_05A_SOFT_UI_ADDENDUM.md)). Xanh công nghệ #0A6CFF dùng nhận diện và liên kết phù hợp nền. Tím #7B3FF2 dành cho gợi ý AI hoặc hình thoi P1 theo ngữ cảnh. Cam #FF7A1A dùng cảnh báo có nhãn riêng.

| Trạng thái giao thông | HEX | Dấu hiệu | Điều kiện |
|---|---|---|---|
| Thông thoáng | #1FC7A6 | Liền | V/C < 0,70 |
| Chậm | #FFC83D | Gạch thưa | 0,70 ≤ V/C < 0,95 |
| Ùn tắc | #FF7A1A | Gạch dày | 0,95 ≤ V/C < 1,20 |
| Tê liệt | #E5383B | Chấm và dấu × | V/C ≥ 1,20 hoặc dừng hẳn |

Dữ liệu V/C thiếu hoặc chưa xác minh dùng dấu gạch cùng nhãn. Dừng hẳn cần nguồn xác nhận. Tốc độ quan sát và V/C là hai trường riêng.

| Ưu tiên | HEX | Hình |
|---|---|---|
| P0 · Khẩn cấp | #E5383B | Lục giác |
| P1 · Cao | #7B3FF2 | Thoi |
| P2 · Vừa | #0A6CFF | Tròn |
| P3 · Thấp | #6B8AB8 | Vuông |
| P4 · Thông thường | #9AA5B8 | Chữ P4 |

Cảnh báo dùng tiêu đề và loại sự kiện. Gợi ý AI dùng nhãn AI, lý do và nguồn. Màu có thể trùng giữa các nhóm, nên legend và trường ngữ nghĩa phải riêng.

Cặp xanh công nghệ trên trắng đạt 4,56:1. Nút chính nền sáng dùng token triển khai #174FB7 với trắng để tăng dư địa tương phản. Nút chính nền tối dùng #A9CAFF với #0B1B3F. Preview có ma trận 30 cặp (thêm chữ trên vùng lõm và viền điều khiển trên nền) và mô phỏng protanopia, deuteranopia, tritanopia bằng ma trận Machado mức 1,0; kiểu nét, hình và nhãn giữ nguyên.

[Token JSON](PHASE_05A_DESIGN_TOKENS.json) · [Color board](../../apps/design-system/index.html#colors) · [WCAG 2.1](https://www.w3.org/TR/WCAG21/) · [Ma trận Machado](https://colour.readthedocs.io/en/develop/generated/colour.matrix_cvd_Machado2009.html)
