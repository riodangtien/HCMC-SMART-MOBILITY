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
