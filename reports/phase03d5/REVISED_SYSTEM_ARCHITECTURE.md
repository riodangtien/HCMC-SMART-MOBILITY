# Kiến trúc toàn hệ thống local-first

```mermaid
flowchart LR
  GIS["Bundle GIS đã khóa"] --> SIM["SUMO + TraCI (chủ sở hữu trạng thái mô phỏng)"]
  RUN["Runner / job lifecycle"] --> SIM
  SIM --> OBS["Snapshot + closed-minute observer"]
  OBS --> AI["Registry dự báo + adapter"]
  OBS --> GATE["Policy / Safety Gate"]
  AI --> GATE
  GATE --> SIM
  OBS --> STORE["Manifest + Parquet/JSONL; SQLite metadata đề xuất"]
  GATE --> STORE
  STORE --> API["FastAPI localhost / OpenAPI + WebSocket"]
  MOCK["Mock identity + consent scope"] --> API
  API --> WEB["React/TypeScript + MapLibre: Dashboard"]
  API --> APP["Citizen App demo"]
  API --> TWIN["Unity renderer"]
  API --> LAB["Defense Mode + replay/exports"]
  UX["Figma + design tokens + kiểm thử thật"] -.-> WEB
  UX -.-> APP
  UX -.-> TWIN
```

## Biên và các giao diện đề xuất

- **Hiện có.** `scripts/prepare_network.py`, `services/simulation`, `services/ai_engine`, `services/signal_control`, CLI và offline exports. Giữ SUMO là nguồn duy nhất của trạng thái actual. Chính sách S2/S3, dashboard/app/database/Unity và API là thiết kế chưa chạy.
- **Command plane.** API đề xuất `POST /runs` (scenario/pin + idempotency), `POST /runs/{id}/stop` và `POST /runs/{id}/proposals/{id}/approval` theo role. Worker một owner của mỗi TraCI session. Client chỉ gửi ý định vào queue, trạng thái và Safety Gate kiểm trước apply. Cổng HTTP không gọi trực tiếp controller hoặc thiết bị.
- **Read plane.** `GET /runs/{id}/manifest`, `/snapshots`, `/forecast`, `/decisions`, `/metrics`, `/export` và stream WS theo `run_id` + sequence. Envelope `schema_version, run_id, scenario_id, network_version, data_class, mode, seq, sim_time_s, observed_at, age_s, quality`. Forecast có `origin_s, valid_at_s, horizon_s, version, status`. Event có TTL, schema validation và replay cursor; polling khi WS mất.
- **Kho lưu.** Giữ JSONL/Parquet/CSV bất biến, manifest SHA/Audit. SQLite một máy cho chỉ mục jobs/replay/consent mock, đánh giá transaction/cancel/idempotency trước quyết định. PostgreSQL/PostGIS hoặc Docker chỉ khi throughput, nhiều người dùng hoặc truy vấn không gian mà cấu hình nhẹ không đáp ứng. Dữ liệu minh chứng và dữ liệu nghiên cứu tách khỏi thư mục app.
- **Identity mock.** Tenant/run scope, mục đích consent, claims synthetic boolean theo chuyến, TTL/revoke. Không liên kết điểm cá nhân, không tài liệu định danh. OWASP abuse cases cho ACL theo run, export traversal, job flooding và dữ liệu nhạy cảm trong log. Hash bảo toàn integrity, không biến file lạ thành nguồn đáng tin.
- **Client.** React/TypeScript và MapLibre sau khi duyệt tokens, base map/offline tiles có quyền; Unity đọc hợp đồng qua adapter, Blender tạo asset nếu cần, Figma cho Track A. Không đưa app/Unity vào lock Python khi chưa có nhu cầu thực nghiệm. Launcher thực thi service cục bộ và hiển thị PID/port readiness; khi hạn chế tài nguyên chuyển replay theo lựa chọn người dùng.

Cổng tích hợp tối thiểu là replay offline với nguồn và run IDs xuyên lớp, sau đó live-bound job theo 1 simulator và UI. Cổng mở nhiều chức năng thuộc Phase 07 sau cổng 03E/03F/04/05/06. Hiện Phase 03D.5 chỉ có đặc tả. [SUMO TraCI](https://sumo.dlr.de/docs/TraCI/) · [Yêu cầu chức năng](SYSTEM_FUNCTIONAL_REQUIREMENTS.md)
