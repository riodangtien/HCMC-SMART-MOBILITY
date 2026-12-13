---
name: gis-urban-mapping
description: "Chuẩn hóa dữ liệu đường đô thị, kiểm chứng CRS, topology và xuất dữ liệu dùng trong mô phỏng."
---

# Mục đích và kiến thức

CRS hình học nguồn và CRS đo theo mét có mục đích khác nhau. ID phiên bản mạng giữ liên kết giữa OSM, SUMO và bảng kết quả.

## Quy trình

Ghi nguồn, quyền và CRS. Kiểm tra invalid/empty, topology, hướng, connectivity và units. Chuyển CRS tường minh trước đo; tách mạng tổng hợp khỏi hành lang thật.

**Công cụ** dùng GeoPandas, pyogrio, Shapely, pyproj; QGIS/OSMnx khi có nhu cầu được duyệt.

## Nghiệm thu

GeoJSON đọc được, CRS nguồn xác định, hình học hợp lệ, phép đo ở CRS phù hợp và metadata có đủ xuất xứ.

Lỗi thường gặp: Dùng độ thay cho mét hoặc gán EPSG để che tọa độ không rõ nguồn.

An toàn: Không lấy vị trí cá nhân; tuân thủ giấy phép dữ liệu mở và kiểm tra attribution trước phân phối.

## Ví dụ và phép thử sử dụng

Fixture GeoJSON dùng EPSG:4326, chuyển EPSG:32631 để thử chiều dài tại tọa độ tổng hợp.

Chạy test_geojson_and_crs; giải thích vì sao không dùng CRS thử này cho hành lang TP.HCM.

Tài liệu chính thức: [GeoPandas Projections](https://geopandas.org/en/stable/docs/user_guide/projections.html).
