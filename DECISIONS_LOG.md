# Nhật ký quyết định và thay đổi

| ID | Quyết định/thay đổi Phase 01 | Bằng chứng hoặc lý do |
|---|---|---|
| D-001 | Chọn workspace độc lập ngoài OneDrive, Git main cục bộ | Target vắng trước `mkdir`, có dung lượng và Git trả đúng toplevel |
| D-002 | Hướng C dài hạn, chỉ hoàn thành nền tảng và fixture | Phê duyệt Phase 01 bằng văn bản; phạm vi GVHD ghi trong `docs/RESEARCH_SCOPE_DECISIONS.md` |
| D-003 | Python 3.12.15 của uv trong repo, không bin PATH/registry | `--no-bin --no-registry`; cache và runtime đặt theo tiến trình |
| D-004 | SUMO/TraCI/sumolib cùng 1.29.0 từ PyPI, dùng wheel Windows | Bớt yêu cầu admin, có SUMO/GUI/netconvert, khóa checksum trong `uv.lock` |
| D-005 | Nội dung tối thiểu gồm GIS, csv/json/parquet, tài nguyên và fixture | GeoPandas, PyArrow và psutil vào nhóm simulation; hoãn OSMnx, QGIS, DB, Docker và AI GPU |
| D-006 | Không thêm MCP, dùng official docs và CLI/SDK | `reports/MCP_SETUP_REPORT.md` |
| D-007 | Viết 11 skill, hoãn 9 skill theo mốc | Codex `skills/list` nhận diện 11 và 0 lỗi |
| D-008 | Giữ mẫu nguồn và kết quả có nhãn riêng | SHA-256 3 tệp, metadata fixture, run manifest và đầu ra nằm ngoài Git |
| D-009 | Gọi phê duyệt từng lệnh cho tải chính thức và loopback | DNS lỗi trong sandbox thường; TraCI lỗi WinError 10013 trước phép thử được cấp quyền. Không đổi chính sách. |
| D-010 | Commit bằng danh tính Codex cục bộ | Chỉ truyền cấu hình trên lệnh commit, không sửa thông tin tác giả Git của người dùng |

## Phase 02

| ID | Quyết định | Cơ sở |
|---|---|---|
| D-011 | Dùng mạng OSM Văn Thánh PROVISIONAL, 7 cụm khảo sát và 5 trục | Người dùng cho phép nguyên mẫu trước xác nhận GVHD |
| D-012 | Xuất GeoJSON/WGS84, bản đồ UTM 48N, giữ trường OSM và SUMO riêng | Truy xuất nguồn; lặp dựng mạng cùng hash |
| D-013 | Chặn bảo thủ 9 ràng buộc bị importer bỏ qua ở tầng sinh tuyến | Log và validation, chưa coi là hiệu chỉnh biển cấm hiện trường |
| D-014 | Bốn class, lane-based, profile nhu cầu synthetic | Không có số đếm, độ rộng hoặc hành vi ngang đã xác minh |
| D-015 | Giữ cohort đầy đủ và hai KPI TTI/V/C ở null | Tránh thiên lệch chuyến hoàn thành và thiếu mẫu số độc lập |
| D-016 | Sửa tau 0,95 thành 1,0 vì bước 1 s; giữ lịch sử thử | SUMO cảnh báo và có va chạm trong benchmark đầu. Đã test lại cùng cổng. |
| D-017 | Giữ các nấc 100–10.000 và đánh dấu nấc cuối FAIL | 6.045 hoàn thành, 410 teleport. Kết luận giới hạn mô hình, không phải phần cứng. |
| D-018 | Chỉ chọn Matplotlib 3.11.2 vào group plotting cho hình đo | Không đổi package Phase 01 |
