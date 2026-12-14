# Hợp đồng dữ liệu v1

Schema [event v1](../../schemas/phase03g-event-v1.schema.json) gồm 18 loại payload. `run_manifest`, `network_metadata`, `simulation_status`, `vehicle_snapshot`, `lane_snapshot`, `signal_state`, `forecast_prediction`, `traffic_classification`, `cluster_summary`, `routing_recommendation`, `departure_recommendation`, `cms_research_result`, `dpla_state`, `controller_decision`, `safety_event`, `fairness_metric`, `kpi_summary`, `replay_event`.

| Trường chung | Quy tắc đọc |
|---|---|
| schema_version, run_id, scenario_id, sequence | Sequence tăng theo thứ tự append, dùng làm cursor. Snapshot xuất cuối lượt có thể có simulation time nhỏ hơn status trước đó. Đồng bộ hiển thị theo timestamp trong run. |
| sim_time_s, wall_time_utc | Đồng hồ SUMO ở đơn vị giây và UTC wall clock; timestamps null khi chưa có t hoặc khi bước pre-trip ngoài vòng lặp. |
| network_sha256, data_source, data_quality | Kiểm tra hash và scope trước khi overlay; không ghép mạng. |
| model_version, policy_version, units | Nullable nếu không áp dụng; forecast có feature_end_s, issued_at_s, target_s và horizon_s riêng. |
| null_semantics, error_code | Null là thiếu, không được hỗ trợ, bị ẩn hoặc không áp dụng theo ngữ cảnh. Giá trị 0 giữ nghĩa số đo 0. |
| payload | Trường mỗi kind giới hạn bằng schema và allowlist runtime. Traces native giữ lịch sử; product views đọc trường đã lọc. |

Event hiện chảy live ở mức tiến độ và được chuẩn hóa từ trạng thái RAW, decision và KPI sau khi kết thúc run. Cluster summary, fairness metric và replay event có contract; cluster/fairness hiện cung cấp bằng bảng nghiên cứu và replay trả mode qua adapter. Artifact replay lịch sử F2 v1, routing v3 và departure v4 được xác minh bởi verifier gốc. Phase 04 bổ sung realtime domain stream theo thiết kế.
