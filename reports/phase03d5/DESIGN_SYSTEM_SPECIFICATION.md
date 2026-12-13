# Design System tham chiếu BC, chuẩn hóa theo ĐC

## Token màu và hai thang riêng

| Token | HEX | Nghĩa và quy tắc sử dụng |
|---|---|---|
| Technology Blue | #0A6CFF | Primary action, liên kết, P2 khi kèm circle/P2 |
| Night Navy | #0B1B3F | Nền tối dashboard phòng điều hành |
| White | #FFFFFF | Nền sáng và khoảng thở |
| AI Purple | #7B3FF2 | Nội dung AI đề xuất, P1 khi kèm diamond/P1 |
| Warning Orange | #FF7A1A | Cảnh báo, dải ùn tắc hoặc countdown có nhãn |
| Traffic Teal | #1FC7A6 | V/C <0,70, đường liền |
| Amber | #FFC83D | 0,70 ≤ V/C <0,95, gạch thưa |
| Warning Orange | #FF7A1A | 0,95 ≤ V/C <1,20, gạch dày |
| Emergency Red | #E5383B | V/C ≥1,20 hoặc dừng, đường chấm + icon. P0 là red/hexagon/P0 riêng. |
| Slate Blue | #6B8AB8 | P3 hình vuông và nhãn |
| Neutral Gray | #9AA5B8 | P4 thông thường, không icon ưu tiên và luôn có nhãn |

UNKNOWN dùng nhãn/hoa văn riêng, không tái sử dụng P4 để giả như tình trạng giao thông thường. Các band V/C chỉ dùng khi mẫu số đủ. P0–P4 là năm giá trị với bốn tầng có ưu tiên, enum đang chờ xác nhận ngôn ngữ. Ba lớp classifier BC Bảng 4.10 chưa tự động ánh xạ với bốn band này. Màu foreground/background phải kiểm theo cặp. Giữ token gốc làm palette, dùng variant đạt tương phản ở nơi text/icon tương tác. [WCAG 2.2](https://www.w3.org/TR/WCAG22/)

| Bậc chữ BC Bảng 5.2 | UI mẫu | Màn hình tường |
|---|---|---|
| Title, Be Vietnam Pro Bold | 28 pt | 64 pt |
| Subtitle, Be Vietnam Pro SemiBold | 20 pt | 40 pt |
| Body, Be Vietnam Pro Regular | 16 pt | 28 pt |
| Số liệu, Roboto Mono Medium | 16–32 pt | 32–96 pt |
| Chú thích, Be Vietnam Pro Regular | 13 pt | 22 pt |

16:9, lưới 12 cột, bản đồ khoảng 60% ở tổng quan, ánh sáng tối mặc định. Mobile 390 × 844 pt, 4 cột, vùng chạm mẫu tối thiểu 48 × 48 pt theo BC `5.5. Hỗ trợ reflow/zoom, focus, bảng thay map, accessible names, ngữ cảnh tiếng Việt, thông báo không dựa chỉ màu và không phụ thuộc mở external fonts. Giữ font license trong gói nếu đóng offline.

**Iconography.** 48 icon tham chiếu từ sáu nhóm phương tiện, hạ tầng, trạng thái, sự kiện, AI/dữ liệu và riêng tư. Dựng 24×24 px, safe inset 2 px, stroke 2 px đầu bo, outline và filled, đặt tên và alt/nội dung text khi truyền tải ý nghĩa. Không dùng logo VNeID chính thức. Có Figma library và SVG, checklist mức nhận biết theo thử nghiệm thật.

**Motion và data story.** BC Bảng 5.3 nêu micro 150–300 ms, screen 300–500 ms, warning thường 300 ms và lan 600 ms, lớp forecast mờ 40% như tham chiếu. P0 dùng nhãn/hình tĩnh mặc định, chọn motion tùy reduced motion và test accessibility. Storyboard 60 s/12 khung là mở rộng theo ĐC Bảng 3, không ảnh hưởng cổng Figma. 10 infographic tham chiếu Phụ lục D gồm chỉ số bối cảnh, Venn, ba tầng, luồng dữ liệu, ML/graph, cluster, chuyến đi, DPLA, privacy và kết quả. Không copy sáu số minh họa của BC làm KPI hiện tại. Dữ liệu hiển thị phải kèm run/cohort/source, đơn vị và timestamp. [Dashboard](DASHBOARD_PRODUCT_SPECIFICATION.md) · [App](CITIZEN_APP_PRODUCT_SPECIFICATION.md)
