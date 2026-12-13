# Rà soát 20 skill đã đề xuất tại Phase 01

| Skill trong danh sách gốc | Thực trạng Phase 03C |
|---|---|
| smart-mobility-domain | Có, dùng phạm vi mô phỏng |
| scientific-research | Có, tham chiếu bài gốc và preregistration |
| system-architect | Có, tham chiếu thiết kế controller |
| project-manager | Có, dùng milestones và bàn giao |
| sumo-traffic-simulation | Có, dùng S0, cổng và lưu các run fail |
| traci-integration | Có, dùng TraCI và suite hồi quy |
| gis-urban-mapping | Có, dùng phạm vi và bản đồ coverage |
| mobility-ux-ui | Có, mốc sau |
| scientific-data-analysis | Có, mở rộng cohort/run clusters và tests |
| software-qa-testing | Có, dùng regression và chứng cứ lỗi |
| research-documentation | Có, dùng báo cáo và lineage |
| traffic-ai-forecasting | Có, mở rộng deep learning và đánh giá |
| traffic-signal-optimization | Hoãn triển khai, Phase 03D mới có thiết kế |
| dynamic-priority-lane | Hoãn |
| unity-digital-twin | Hoãn |
| fastapi-backend | Hoãn |
| react-dashboard | Hoãn |
| postgresql-postgis | Hoãn |
| vneid-mock-security | Hoãn |
| performance-optimization | Có, mở rộng benchmark model/RSS |

Tổng 13/20 skill gốc hiện có, gồm hai skill đã bổ sung ở Phase 03AB. Thêm một skill `spatio-temporal-graph-learning` vì workflow graph có điều kiện lập chỉ mục và phép thử riêng. Deep learning và model evaluation nằm trong skill dự báo, phân tích và hiệu năng. Các skill thay đổi đều có nguồn, quy trình và lệnh test. [Bằng chứng](EVIDENCE_INDEX.md)

Preflight discovery Phase 03C dùng `codex-cli 0.177.4`, cấu hình Codex home trong runtime riêng, `skills/list` từ thư mục repo. Xác nhận 14/14, 0 lỗi nạp. Fixture kiểm skill graph và phép thử từng nhóm chuyên môn ở báo cáo kiểm thử.
