# Backend readiness cho Phase 04

| Interface dự kiến | Request | Response và lỗi |
|---|---|---|
| GET /v1/catalog, /health/live, /health/ready | Không có thông tin cá nhân | Phiên bản, mạng và gate khả dụng; liveness chỉ báo tiến trình, readiness chỉ khi required data/checksum hợp lệ |
| POST /v1/runs | scenario, network, seed, load, model, idempotency key | 202 + run_id; 422 schema, 409 conflict, 503 dependency; cùng key và nội dung trả cùng run |
| GET /v1/runs/{id}, POST /v1/runs/{id}/cancel | run_id | Schema status, clock, progress, lỗi, cancel accepted hoặc trạng thái terminal |
| WS /v1/runs/{id}/events?after=seq | Cursor sequence | Envelope v1, heartbeat không tăng sequence nghiệp vụ, resume/checkpoint; gap yêu cầu tải phần đã ghi qua HTTP |
| GET /v1/runs/{id}/replay, /artifacts, /export | Cursor, kind, manifest ID | Xác minh SHA, giới hạn dung lượng, file set cố định, 404/409 nếu thiếu hoặc hỏng |
| POST /v1/forecast, /routing, /departures | run/model/graph/sim_time và route tokens mô phỏng | Một response có provenance, age, coverage, status, reason; ETA interval null khi blocked |
| POST /v1/mock/sessions, /mock/consents | Token synthetic, các phạm vi consent và TTL | Phạm vi mock, revoke/expire thử nghiệm, không JWT định danh thật |
| GET /v1/research/cms, /research/dpla, /dashboard, /citizen, /twin | run_id và projection | Aggregate môn nghiên cứu, đồ thị/read-only stream; scope V2/fixture rõ |

Dùng FastAPI local-first với kiểm tra schema tại service boundary. Worker subprocess trên Windows giới hạn một SUMO job, dùng bộ điều phối đã có. Request thread không sở hữu simulationStep. Background job API phải ghi bền job state và recovery, dùng SQLite khóa metadata/idempotency, JSON config + JSONL append, Parquet KPI. Thử trước một worker Uvicorn và mức giới hạn queue/subscribe. Khi restart, trạng thái RUNNING thiếu owner → interrupted/FAILED và giữ artifact partial. PostgreSQL/PostGIS chỉ khi cần truy vấn không gian nhiều mạng hoặc nhiều tác giả đồng thời. Nghiên cứu hiện chưa triển khai endpoints hay DB server. [FastAPI features](https://fastapi.tiangolo.com/features/) · [FastAPI WebSockets](https://fastapi.tiangolo.com/reference/websockets/)
