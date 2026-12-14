# API Phase 04

Địa chỉ cục bộ mặc định là `http://127.0.0.1:8000`. JSON có phiên bản, dữ liệu mô phỏng có nhãn PROVISIONAL (V2) hoặc SYNTHETIC (fixture). Các endpoint health và catalog không yêu cầu cookie. Native IDs không nhận địa chỉ hoặc hồ sơ cá nhân. Độ tuổi theo giây UTC và sim_time_s là hai đồng hồ riêng. Lỗi chuẩn bao bọc `{"error":{"code":"…"}}`, schema sai có field loc/type. 400 Host, 403 Origin, 401 mock session, 404 ID, 409 conflict/cursor/replay, 413 kích cỡ, 422 DTO/scope, 429 rate limit, 503 dependency.

| Method và path | Request / ví dụ | Đầu ra và điều kiện |
|---|---|---|
| GET /health/live, /health/ready | GET không body | LIVE/READY, dependencies và trạng thái optional |
| GET /v1/version, /v1/catalog, /v1/networks, /v1/models, /v1/capabilities | GET không body | Versions, scenario names, configs, model/graph and reasons |
| GET /v1/models/{model_id} | hist-gradient-boosting | Registry và compatible horizon hoặc 404 |
| GET /v1/networks/{network_id}/map | layer=junctions&crs=wgs84 | Geometry V2, fixture chỉ local-m |
| POST /v1/runs | Body mẫu dưới đây, Idempotency-Key | 202, Location và RunStatus |
| GET /v1/runs, /v1/runs/{run_id} | limit=30 hoặc run ID | Trạng thái bền, reason, age và checkpoint |
| POST /v1/runs/{run_id}/cancel | ID đang active/queued | 202, cancel_requested hoặc 409 |
| GET và WS /v1/runs/{run_id}/events | after=0, HTTP limit=50 | Events v1, heartbeat/gap/terminal qua WS, HTTP cursor age |
| GET /v1/runs/{run_id}/replay | after, limit, start_s, end_s, kind | RECORDED REPLAY sau verify hoặc 409 |
| GET /v1/runs/{run_id}/artifacts | ID local hoặc alias | Metadata đã kiểm và chỉ mục allowlist |
| GET /v1/runs/{run_id}/artifacts/{artifact_id} | manifest, kpi, kpi-parquet khi có | Manifest đã lọc hoặc bytes cùng SHA, 404 nếu không được phép |
| GET /v1/runs/{run_id}/export | ID local hoặc alias đã sealed | ZIP research và header X-Artifact-SHA256 |
| POST /v1/forecast | graph SHA, registry_id, edge, feature/issue/target/as_of, horizon, synthetic features | Speed điểm m/s, source, coverage và reason, field thiếu trả fallback hoặc unavailable |
| POST /v1/routing | origin_edge, destination_edge, vehicle_type, network ID/hash, departure_s, preference và context tùy chọn | Edge sequence, distance, ETA qua guard, source/cost breakdown |
| POST /v1/departures | original_route, original/earliest/latest/as_of, vehicle type, graph, mode, opted_in và cookie tùy chọn | KEEP_ORIGINAL hoặc RECOMMEND cùng schedule penalty, shift, reason |
| POST /v1/mock/sessions | {"ttl_s":900} | 201 alias và session-cookie HttpOnly |
| GET /v1/mock/session | Cookie cùng origin hoặc guest | Alias synthetic, consent scopes/expiry, mock attrs |
| POST /v1/mock/consents | {"scopes":["schedule"],"ttl_s":300} | Scope đã ghi, TTL không vượt session |
| POST /v1/mock/consents/revoke, /v1/mock/session/logout | Cookie của mock session | Rút scopes hoặc xóa session, guest vẫn dùng route mô phỏng |
| GET /v1/research/cms, /policies, /explanations | run_id cho đọc kết quả, policies không cần | Reference states, tổng hợp tier/reason mô phỏng |
| GET /v1/research/dpla, /states, /events | run_id, events thêm cursor | Actual/proposed fixture data hoặc unavailable |
| GET /v1/dashboard/{screen} | 1–5, run_id và after tùy chọn | Projection read-only, map/KPI/live endpoint theo screen |
| GET /v1/citizen/{screen} | 1–10 | Contract state, service link, optional mock session |
| GET /v1/twin/{mode} | mirror/forecast/what-if, run_id, after, other_run_id | Stream/frame hoặc đối chiếu KPI compatible |
| GET /v1/event-schema, /openapi.json, /docs | Không body | Schema versioned và Swagger local |

```http
POST /v1/runs
Content-Type: application/json
Idempotency-Key: demo-s0-seed95321

{"scenario_id":"S0","network_id":"van-thanh-v2","seed":95321,"load":"low","forecast":"off","streaming":true}
```

`GET /v1/capabilities` công bố alias replay lưu sẵn. Ví dụ trực tiếp, latency và response bodies của HTTP/WebSocket kiểm tra ở `work/pilot-final/`. Mẫu không chứa cookie hoặc token. Unit test và end-to-end được dẫn ở [báo cáo kiểm thử](PHASE_04_TEST_REPORT.md).
