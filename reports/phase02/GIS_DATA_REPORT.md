# Dữ liệu GIS Văn Thánh

**PROVISIONAL · © OpenStreetMap contributors · ODbL 1.0**

Bbox WGS84 `106.7080, 10.7885, 106.7250, 10.8033`. Nguồn công khai Overpass tải **13/12/2026 11:44:10 (Asia/Bangkok)**, timestamp dữ liệu OSM `2026-12-13T04:42:50Z`. XML gốc 690.701 byte, SHA-256 `d0b390f525d324857946742c147ac679d9ccdc39f9d6a4a8ef23ebc6f271d1c8`; truy vấn lưu cùng metadata trong `datasets/metadata/`. Kho có bản gốc cục bộ và tệp cung cấp khi cần đọc độc lập.

| Giai đoạn | Kết quả |
|---|---|
| Lọc đường và giao thông công cộng, lấy nút và quan hệ | 4.413 nút OSM, 1.134 way đường, 21 quan hệ hạn chế rẽ trong extract |
| Chuyển loại xe và kết nối | Cụm liên thông yếu lớn nhất, 1.016 nút SUMO và 1.942 cạnh có hướng |
| Thuộc tính theo cạnh | 1.942 cạnh nối được ID way OSM. Có tag oneway trên 530, lanes tổng trên 473 và maxspeed tổng trên 340 cạnh. Dữ liệu hướng/ngược, lanes theo chiều và maxspeed theo chiều có trường riêng. |
| Cầu/hầm/khác mức | 24 cạnh có tag bridge, 4 có tunnel, 40 có layer. Kiểm tra node nội bộ chung theo nhãn lớp, tiếp tục xác minh giao khác mức trên hiện trường. |
| Xuất GIS | `edges.geojson`, `boundary.geojson`, `transit.geojson` trong WGS84, chuyển EPSG:32648 cho bản đồ và phép đo mét. |
| Bản đồ phạm vi | J1–J7 với 5 trục xem xét. Ga Văn Thánh, Tân Cảng và bến xe buýt Văn Thánh được đánh dấu. |

OSM values nằm ở các cột `*_osm`, mặc định/diễn giải SUMO ghi `*_sumo`. Theo cách này có thể nhận biết số làn hoặc tốc độ chưa xác minh. Việc cắt/lọc giữ đầu mút cần thiết nên bbox là ranh trích xuất, có thể có cạnh giao biên kéo dài qua khung. Các nút cụt có thể là biên mô hình hoặc đường cụt địa lý.

Lệnh: `python -m scripts.prepare_network --target datasets/processed/van-thanh-v2` rồi `python -m scripts.validate_network --bundle datasets/processed/van-thanh-v2 --raw datasets/raw/van-thanh.osm.xml`. Lặp dựng sang một thư mục khác cho cùng hash mạng. [OSM Copyright](https://www.openstreetmap.org/copyright). [SUMO OSM import](https://eclipse.dev/sumo/docs/Networks/Import/OpenStreetMap.html).
