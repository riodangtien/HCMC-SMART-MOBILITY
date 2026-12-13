# Đối chiếu J1–J7 với Văn Thánh V2

Phạm vi địa lý và tên điểm lấy từ `datasets/metadata/van-thanh-study.json`, OSM Overpass chụp ngày 13/12/2026 (ODbL, © OpenStreetMap contributors). Bảng CSV đối chiếu node OSM, tọa độ OSM và SUMO, các way chạm node với tên và thẻ cao độ, stem edge khớp ID nguồn, cạnh vào/ra và lane. Tệp `gis-audit.json` lưu provenance và cấu trúc. Một mã way suy từ stem được đánh dấu là suy theo quy tắc định danh và kiểm tra tồn tại trong snapshot.

| Điểm | OSM node, đồng thời là SUMO junction | Loại SUMO | TLS gần nhất theo hình học | Khoảng cách OSM→TLS |
|---|---|---|---|---:|
| J1 Hàng Xanh | 2030638872 | priority | 9415490908 | 20,46 m |
| J2 Điện Biên Phủ – Nguyễn Gia Trí | 729523408 | priority | 13441692404 | 372,67 m |
| J3 Điện Biên Phủ – hẻm 602 | 2022539300 | priority | 2146838337 | 376,81 m |
| J4 Điện Biên Phủ – Nguyễn Văn Thương | 7975327079 | priority | 2146838337 | 408,24 m |
| J5 Điện Biên Phủ – Nguyễn Hữu Cảnh | 2028465981 | priority | 2146838337 | 104,54 m |
| J6 Điện Biên Phủ – Ung Văn Khiêm / Tân Cảng | 728690586 | priority | 14249465714 | 16,42 m |
| J7 Nguyễn Hữu Cảnh – Ngô Tất Tố | 1774287489 | priority | 14100506944 | 50,05 m |

Khoảng cách dùng cung tròn bán kính 6.371.008,8 m; kiểm tra trước đây dùng phép đo khác và cho J5 khoảng 104,51 m. Không có chỉ số controlled link trực tiếp tại bảy priority junction. Cột đường nối duyệt tối đa năm cạnh theo chiều chạy và kết nối passenger lane hợp lệ, đưa danh sách controlled link khớp cạnh cuối/đầu nếu có. Không nội suy rằng đường nối vượt quá năm cạnh vắng mặt, hoặc rằng các đường cắt nhau trên mặt phẳng nối được. Thẻ layer/bridge/tunnel trống là chưa xác minh cao độ, ưu tiên kiểm tra J1, J5, J6. Chưa có xác nhận vị trí và giai đoạn tín hiệu hiện trường từ GVHD.
