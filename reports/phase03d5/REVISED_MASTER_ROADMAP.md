# Master Roadmap đã điều chỉnh

| Mốc | Tiền đề | Definition of Done và cổng nghiệm thu | Hiện trạng |
|---|---|---|---|
| 00 Environment Audit | Quyền đọc workspace | Tool, MCP, skills, gap và hạn chế được kiểm | Đã có hồ sơ |
| 01 Professional Setup | 00 | Repo/lock/smoke/docs/skills | Đã nghiệm thu nền |
| 02 Traffic Simulation Foundation | 01, map nguồn | GIS v2, S0, demand và KPI tái lập | Đã nghiệm thu kỹ thuật |
| 03AB Data Engineering & Baseline Forecasting | 02 | Run-disjoint V1, baseline CPU, train/test logs | Đã hoàn thành kỹ thuật |
| 03C Advanced AI Forecasting | 03AB | V2, H5/H15, 8 mô hình, registry, holdout mới | Đã nghiệm thu kỹ thuật |
| 03D Traffic Signal Control | 03C, fixture | 53 tests, 25 pilot + replay tại site qua audit | Đã nghiệm thu kỹ thuật giới hạn một nút |
| 03D.5 Full Research Alignment | 03D, hai tài liệu gốc | RTM, gates, hai tracks, spec, checklist, hồ sơ nguồn và regression | Bàn giao chờ xem xét |
| 03E.0 Signal Network Remediation & Multi-junction Readiness | Phê duyệt sau 03D.5, nguồn/GVHD địa bàn | Mapping/phase/storage/detectors qua cổng 1→3→5–7→hành lang, v3 có diff và checksum hoặc BLOCKED có lý do | Đề xuất ưu tiên P0 |
| 03E.1 Smart Routing | Graph hợp lệ và target scope | Baseline shortest path legal, ETA, so reroute với baseline cùng seed, retention tối thiểu | Chờ phê duyệt |
| 03E.2 Departure Time Optimization | 03E.1, policy opt-in | Giờ gợi ý giới hạn, giữ trường hợp không linh hoạt, route-only/departure-only, cohort S2 | Chờ phê duyệt |
| 03E.3 AI Mobility Clustering | Dữ liệu được phép, flow/capacity | K-means/Ward, stability và metrics, reports aggregate; nếu thiếu nguồn thì BLOCKED | Nâng cấp có điều kiện |
| 03F CMS, DPLA & Person-delay Optimization | Decision rules, V/C/occupancy, safety, 03E | CMS theo chuyến, app mock claim, lane-state sim, person-delay và fairness S3 paired | Cổng GVHD và test safety riêng |
| 03G AI Engine Integration | 03C, 03E/03F đạt phần cần | Registry/provenance thống nhất, coverage, classifications, drift/guardrails; H30/60 và RL theo feasibility | Không cam kết mở horizon |
| 04 Backend, API, Database & Mock Identity | Schema có prototype, security/consent review | Loopback API/WS, local storage, export, tests ACL/run/timeout và mock claims | Có thể thiết kế hợp đồng sớm, triển khai sau duyệt |
| 05A Visual Identity & Design System | Track A insight và BC tokens | Library Figma/SVG, contrast/motion states và tiêu chí tiếp cận | Chạy song song sau quyền |
| 05B Figma UX/UI | 05A, research tasks | 5 Dashboard + 10 app, flow tương tác và vòng 1 | Hạng học thuật bắt buộc |
| 05C Functional Dashboard & Citizen App | 04, 05B, API/data contract | UI localhost, incident/mock, replay/accessible states, test end-to-end | Hạng prototype tích hợp |
| 06 Unity Digital Twin | GIS/source, snapshot contract và 05A | Mirror/Forecast/What-if prototype địa bàn mẫu, đúng ID/timing và 2D fallback | Hỗ trợ học thuật; cổng kỹ thuật cho demo |
| 07 System Integration & Research Defense Mode | 03G/04/05C/06 đủ mức demo | One-click local, live/replay, ra quyết định, export/checksum, benchmark 16 GB | Chờ stack và test nguyên mẫu |
| 08 Scientific Experiments & User Evaluation | 07, đủ phương pháp/consent/nguồn | Preregister technical/UX, chạy protocol được duyệt, thống kê thích hợp, giữ fail/negative và lineage | Track A có thể test prototype trước mốc này |
| 09 Product Packaging & Research Defense | 08 và checklist ĐC | Báo cáo/slide/bài báo, demo offline và gói evidence checksum | Chờ dữ liệu hợp lệ |

**Ưu tiên.** Trước 03E.0 xác nhận địa bàn, phase sources, detector và scope. Đồng thời Track A có thể hoàn thiện protocol và xin duyệt tuyển mẫu. Điều hướng/giờ được thử lớp mỏng sau graph hợp lệ. S3 chỉ bắt đầu khi V/C/occupancy và policy được chốt. Motion, RL, horizon mới và triển khai đô thị là các nhánh mở rộng, không chặn hồ sơ ĐC. Tiến độ đánh giá theo sản phẩm kiểm chứng, test, người dùng thật và cổng đang mở, không đếm số phase như tỷ lệ hoàn thành. [Track A](DESIGN_MASTER_ROADMAP.md) · [Cổng Phase 03E](PHASE_03E_REVISED_DEVELOPMENT_PLAN.md)

## Phase 03G

Đã tích hợp lõi offline, registry, H15 pilot, classifier candidate và các hợp đồng v1. Phase 04 theo thứ tự: test FastAPI/SQLite local và background jobs, replay/export/status, read-only domain adapters, mock consent, projection Dashboard/Citizen/Unity. Thí nghiệm đầy đủ và Track A tiếp tục theo điều kiện duyệt riêng. [Kế hoạch Phase 04](../phase03g/PHASE_04_DEVELOPMENT_PLAN.md)

## Phase 04

Đã cung cấp backend SQLite/FastAPI offline, WebSocket, mock identity và launcher trên Windows. Chuyển tiếp dự kiến đến visual identity và design system Phase 05A khi người dùng duyệt. Dữ liệu thật, policy và UX study vẫn có gate riêng. [Kế hoạch Phase 05A](../phase04/PHASE_05A_DEVELOPMENT_PLAN.md)
