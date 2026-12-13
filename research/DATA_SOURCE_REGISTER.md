# Sổ nguồn dữ liệu

| Nguồn | Lớp và điều kiện | Bằng chứng |
|---|---|---|
| OpenStreetMap | `mapped_geography`, ODbL 1.0, © OpenStreetMap contributors | Overpass `https://overpass-api.de/api/interpreter`, truy vấn lưu `datasets/metadata/van-thanh.overpassql`. Tải 13/12/2026 lúc 11:44:10 (Asia/Bangkok), timestamp snapshot 04:42:50 UTC. Raw SHA-256 `d0b390f525d324857946742c147ac679d9ccdc39f9d6a4a8ef23ebc6f271d1c8`. |
| Xe, giờ và hướng nhu cầu, dwell, mô hình mặc định | `synthetic`, giả định kỹ thuật | `simulation/configs/vehicle-types.json`, `simulation/configs/demand-profiles.json`, mỗi run lưu seed và SHA-256 |
| Đầu ra S0 | `simulated` | XML SUMO, event và snapshot TraCI, bảng KPI và run manifest; có nguồn mạng và nhu cầu |
| Đếm xe, thành phần phương tiện, công suất hoặc tín hiệu đo thực địa | `observed` chờ duyệt | Chưa nhập. Sau khi được phép, dùng lịch, vị trí, phương pháp và train/validation riêng cho hiệu chỉnh và kiểm chứng. |
| Khảo sát người dùng | `survey` | Không thuộc tập dữ liệu Phase 02. |

Raw OSM XML lấy `out body` cho đường, ga/trạm và hạn chế rẽ, không yêu cầu metadata tài khoản. Nguồn dữ liệu địa lý không cung cấp lượng xe từng giờ cho nghiên cứu này. Tệp nguồn và dữ liệu được xử lý lưu trong các thư mục ignore của repo; bản bàn giao OSM giữ ghi công và giấy phép. [Giấy phép OSM](https://www.openstreetmap.org/copyright). [Hướng dẫn ghi công](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines).
