# Network Map API và CRS

`GET /v1/networks/{network_id}/map?layer=edges|junctions|lanes&crs=local-m|wgs84`. Trả ID stable, geometry, net offset, bbox, data source, network SHA và attribution. Đầu ra coordinates theo longitudinal/latitudinal WGS84 khi yêu cầu, dùng SUMO transform với offset đúng file. Round-trip test từ junction V2 qua lon/lat rồi quay lại local, dung sai 1e-5 m cho các điểm lấy mẫu. Test kiểm phạm vi kinh độ gần 106,7° và vĩ độ gần 10,79°.

Văn Thánh V2 dùng UTM 48N WGS84, network origin offset −686041,30 và −1192430,20 m. Fixture trả LocalFeatureCollection, đơn vị local mét tùy mạng, WGS84 trả 422. Không tải tiles ngoài, kế hoạch MapLibre có thể tự dùng lớp vector kiểm chứng ở Phase 05. [SUMO coordinates](https://eclipse.dev/sumo/docs/Geo-Coordinates.html)
