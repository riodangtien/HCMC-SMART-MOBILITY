# Hiện trạng dự án và mức độ sẵn sàng

| Nhóm | Kết quả đã kiểm | Giới hạn |
|---|---|---|
| Git | Trước audit, main sạch ở `86072c0`. Chỉ sửa tài liệu Phase 03D.5, giữ nguồn và output trước. | Không push. Dùng Git local và SHA evidence. |
| Hồ sơ Phase 00–03D | Kiểm kê 86 báo cáo Markdown gồm 6 Phase 00. ZIP Phase 02/03AB/03C/03D đọc qua CRC; SHA Phase 03C/03D khớp sidecar. | Tệp Phase 02/03AB không có sidecar ở vị trí kiểm, ghi SHA đo độc lập. Phase 01 dùng hồ sơ báo cáo. |
| Thực thi và regression | `53 passed in 24.87s`, fixture loopback, model/graph gate, SUMO control. 15 project skills discovery, 0 lỗi. | Chưa có test chức năng sản phẩm frontend/API/Unity vì chưa triển khai. |
| Runtime | Python 3.12.15, SUMO/TraCI 1.29.0, PyTorch CPU 2.9.1, scikit-learn 1.10.0, GeoPandas 1.2.1, PyArrow 26.0.1. `uv.lock` SHA `9ac3c2b047a14c0f5a03bf2f10b5503b73678cb956ba3ee43209dcdcf2440536`. Node 22.16.0 có trên PATH. | FastAPI/SQLAlchemy/SHAP/UMAP chưa có trong env đo. React/TypeScript/MapLibre/Unity prototype chưa có trong Git, nên không đạt runtime app. |
| Forecast | HistGB pin `7209a8cd27fc5d00395d8ee0f1226ff2d74880e6d5c124815ed23446f9545b8d`, cả hai digest H5/H15 khớp. V2 888.110 rows, 18/7/5, network hash trùng. | Không tái train. Coverage H30/H60 chỉ feasibility. |
| Control | 25 pilot, 25.500 scheduled/completed và 0 actual violation, 0 va chạm, 2 teleports. Một run repeat riêng. | Một site, 51 defaults, on/off như nhau; chiều +7,44% là kết quả bất lợi. |
| Sản phẩm và Track A | Mock/privacy, UI, design, Twin và roadmap có spec. Chưa có prototype Figma đã kiểm hoặc người tham gia thật. | `apps/*`, `services/api`, `database`, `digital-twin/unity` chỉ placeholder. Hoàn thành kỹ thuật phase không đại diện hoàn tất ĐC. |

## Skills và công nghệ/MCP

| Nhóm | Kiểm kê, nhu cầu và thời điểm |
|---|---|
| 14/20 tên ban đầu hiện có | `smart-mobility-domain`, `scientific-research`, `system-architect`, `project-manager`, `sumo-traffic-simulation`, `traci-integration`, `gis-urban-mapping`, `mobility-ux-ui`, `scientific-data-analysis`, `software-qa-testing`, `research-documentation`, `traffic-ai-forecasting`, `traffic-signal-optimization`, `performance-optimization`. |
| 6/20 chưa tạo | `dynamic-priority-lane` → 03F sau phê duyệt; `unity-digital-twin` → 06 sau snapshot; `fastapi-backend` và `vneid-mock-security` → 04 sau schema/review; `react-dashboard` → 05C sau Figma; `postgresql-postgis` chỉ khi có nhu cầu chứng minh. |
| Một skill bổ sung ngoài 20 | `spatio-temporal-graph-learning` cho STGCN. Tổng 15 phát hiện qua CLI Codex 0.177.4. |
| Nhu cầu mở rộng trước khi tạo mới | UX Research và Accessibility trong `mobility-ux-ui` + `scientific-research`. Visual Identity/Design System/Figma mở scope skill UX khi có thư viện. Privacy/Backend/React tới 04/05C. Quản lý thực nghiệm và Defense Mode ưu tiên `scientific-data-analysis`, `software-qa-testing` và `research-documentation`. |
| MCP cấu hình local | `node_repl`, `blender` và `indesign` dạng stdio, enabled tĩnh. Ba namespace có tool trong phiên. Việc phát hiện namespace khác với smoke kết nối ứng dụng thực tế. Chỉ kiểm metadata, không xuất biến cấu hình, URL bí mật hoặc credential. |
| Nhu cầu công cụ theo phase | Figma có ích ở 05A/B khi có quyền workspace, CLI/SDK hoặc Figma MCP nếu được phép. Blender MCP hữu ích tạo asset 06 nếu app thực sự cần. InDesign tùy hồ sơ 09. Docs/Sheets hỗ trợ tài liệu và thống kê khi cần. Không cần MCP cho SUMO/TraCI/Python hoặc GIS CLI. |
| Lựa chọn cài đặt | Giữ PyTorch CPU, scikit-learn, SUMO, GIS. Thử FastAPI/SQLite, React/TS/MapLibre, Unity tương thích theo cổng và budget. Không mặc định GPU training, Docker, PostgreSQL, SHAP/UMAP, cloud telemetry hay cài MCP mới. |

Kanban nghiệm thu dựa trên ma trận yêu cầu, có **16 IMPLEMENTED trong phạm vi hẹp**. Không dùng 16/111 để công bố phần trăm tiến độ vì yêu cầu khác nhau về trọng số/độ lớn. Để tổng hợp, theo dõi số sản phẩm ĐC bắt buộc có bằng chứng, năng lực chạy E2E, mức coverage mô phỏng và quyết định học thuật đang mở.
