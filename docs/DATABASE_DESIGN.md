# Thiết kế lưu trữ

Phase 01 dùng một thư mục cho mỗi run. Manifest JSON mô tả nguồn, seed và phiên bản. KPI CSV/JSON/Parquet dùng chung định nghĩa. XML tripinfo giữ dữ liệu máy sinh để đối chiếu. Không ghi đè run ID hiện có.

| Đối tượng dự kiến | Khóa / ràng buộc |
|---|---|
| network_version, road_edge, road_node | Version và edge/node ID, FK theo version. Geometry CRS xác nhận khi có dữ liệu, chỉ mục GiST nếu dùng PostGIS |
| scenario, simulation_run | Scenario version, run ID bất biến, seed, config hash, trạng thái và nguồn |
| snapshot_edge, kpi_result | Khóa run + sequence/edge hoặc metric/group/window |
| mock_actor, mock_consent_event | ID tổng hợp, purpose, consent_version và thời điểm, tách khỏi khảo sát |

Native Windows giảm số lớp triển khai, nhưng cài service cần duyệt và quản lý cổng, dữ liệu, nâng cấp riêng. Docker có image/version tái lập và volume riêng, nhưng yêu cầu phê duyệt Docker/WSL2, tải image, tài nguyên và kiểm thử daemon. CSV/Parquet đủ cho fixture, dùng tiếp khi nhu cầu ghi đồng thời còn thấp. [PostgreSQL](https://www.postgresql.org/docs/current/). [PostGIS](https://postgis.net/documentation/).
