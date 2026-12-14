# Backlog

| ID | Mô tả | Ưu tiên | Phụ thuộc | Tiêu chí | Trạng thái | Minh chứng |
|---|---|---|---|---|---|---|
| P01-01 | Repo ngoài OneDrive và file nền | P0 | Phê duyệt Phase 01 | Git main, scope file và ignore đúng | DONE | `reports/PROJECT_STRUCTURE.md` |
| P01-02 | Chuyển tài liệu nghiên cứu | P0 | 3 DOCX và 6 báo cáo | 20 tệp, có quyết định phạm vi/nguồn | DONE | `docs/REFERENCES.md`, `docs/RESEARCH_SCOPE_DECISIONS.md` |
| P01-03 | Python riêng và lock khoa học | P0 | uv, tải Astral/PyPI | x64, import, Ruff, pytest | DONE | `ENVIRONMENT_LOCK.md` |
| P01-04 | SUMO, TraCI và GIS | P1 | P01-03 | network, signal, xe, loopback, CRS, lặp KPI | DONE | `reports/SMOKE_TEST_REPORT.md` |
| P01-05 | Thuật ngữ, skill & MCP | P1 | P01-02 | Skill priority nhận diện, MCP quyết định kèm nguồn | DONE | `reports/SKILLS_SETUP_REPORT.md` và `reports/MCP_SETUP_REPORT.md` |
| P01-06 | Bàn giao, đo tài nguyên và commit | P1 | P01-01–05 | 11 báo cáo, commit local, dữ liệu loại Git | DONE | `reports/PHASE_01_SETUP_REPORT.md` |
| P02-01 | Chốt trạng thái đề cương và địa bàn | P0 Phase 02 | Người dùng/GVHD | Quyết định và nguồn hợp lệ | OPEN | `docs/RESEARCH_SCOPE_DECISIONS.md` |
| P02-02 | S0 hành lang hiệu chỉnh | P1 Phase 02 | P02-01 | S0 tái lập và có baseline tài nguyên | DEFERRED | `reports/PHASE_02_DEVELOPMENT_PLAN.md` |
| P02-03 | AI/API/UI/DB/Unity theo cửa mốc | P2+ | S0 và yêu cầu/đồng thuận riêng | Bài thử cụ thể theo lớp | DEFERRED | `docs/MASTER_ROADMAP.md` |

## Milestone Phase 02

| ID | Mô tả | Ưu tiên | Phụ thuộc | Tiêu chí | Trạng thái | Minh chứng |
|---|---|---|---|---|---|---|
| M02.1 | Xác minh môi trường/phạm vi | P0 | Phase 01 | Regression, vùng đánh dấu | DONE | 5/5, research/AREA_SELECTION.md |
| M02.2 | Chuẩn hóa GIS | P0 | M02.1 | Source/hash/CRS/bundle | DONE | GIS_DATA_REPORT |
| M02.3 | Mạng SUMO | P0 | M02.2 | Hướng, pha, route và topology | DONE | NETWORK_VALIDATION_REPORT |
| M02.4 | Xe và nhu cầu | P1 | M02.3 | 4 loại và 4 profile | DONE | VEHICLE_MODEL_REPORT; TRAFFIC_DEMAND_REPORT |
| M02.5 | Engine/S0 | P1 | M02.4 | Chạy TraCI, snapshot, manifest | DONE | S0_BASELINE_REPORT |
| M02.6 | KPI và export | P1 | M02.5 | Công thức, test và 3 định dạng | DONE | KPI_VALIDATION_REPORT |
| M02.7 | Biểu đồ và benchmark | P1 | M02.6 | Đo, ghi nấc PASS/FAIL và hình | DONE đo | 5.000 PASS; 10.000 FAIL |
| M02.8 | Nghiệm thu kỹ thuật và bàn giao | P1 | M02.7 | 12 tài liệu, bằng chứng, 18 tiêu chí có minh chứng | DONE, chờ người dùng | reports/phase02/PHASE_02_COMPLETION_REPORT.md |
| P03-01 | Chốt nguồn và kế hoạch AI | P0 | Nghiệm thu Phase 02, GVHD khi dùng dữ liệu quan sát | Pipeline theo thời gian và baseline có tiêu chí | CHỜ DUYỆT | PHASE_03_AI_DEVELOPMENT_PLAN |

## Milestones Phase 03A–03B

| ID | Mô tả | Trạng thái | Phụ thuộc / chứng cứ nghiệm thu |
|---|---|---|---|
| M03A.1 | Preflight | DONE | Phase 02 đã duyệt, 14/14 trước chỉnh |
| M03A.2 | Quá tải | DONE | Một thay đổi cutoff, giữ tất cả run và log |
| M03A.3 | Chất lượng | DONE | 39.160 bản ghi nguồn, kiểm null/partial/coverage |
| M03A.4 | Generator | DONE | Plan seed phiên bản hóa và ledger nhận/từ chối |
| M03A.5 | Pilot | DONE | Pilot 4/4 rồi mở rộng; 16 accepted |
| M03A.6 | Version/split | DONE | 8/4/4, 4 checksum lặp |
| M03B.1 | Feature | DONE | Graph index, lags, target exact và signal |
| M03B.2 | Baseline CPU | DONE | 5 model ở 2 horizon |
| M03B.3 | Forecast engine | DONE | Model save/load và CLI |
| M03B.4 | Evaluation | DONE | 2 horizon, common test, các nhóm và coverage |
| M03B.5 | Visuals | DONE | Biểu đồ đo và bản đồ |
| M03B.6 | QA/repro | DONE | 23/23, 1.305.600 dự báo khớp tolerance |
| M03B.7 | Bàn giao | DONE kỹ thuật | 15 hồ sơ, ZIP, Git và kế hoạch 03C |


## Milestones Phase 03C

| ID | Kết quả | Trạng thái |
|---|---|---|
| M03C.1 | Preflight và audit, 23/23 | DONE |
| M03C.2 | Dataset V2, 30 run | DONE |
| M03C.3 | Quality gate và final holdout 5 run | DONE với giới hạn coverage |
| M03C.4 | Runtime deep-learning CPU riêng | DONE |
| M03C.5 | ARIMA, 41 cạnh đủ fit | DONE |
| M03C.6 | LSTM CPU | DONE |
| M03C.7 | STGCN 64 cạnh | DONE |
| M03C.8 | Ablation và learning curve validation | DONE |
| M03C.9 | 8 mô hình trên cohort chung | DONE |
| M03C.10 | Inference offline có fallback | DONE |
| M03C.11 | 34/34 và reproducibility | DONE |
| M03C.12 | 19 báo cáo, chỉ mục, ZIP và local Git | DONE kỹ thuật |


[Báo cáo nghiệm thu Phase 03C](reports/phase03c/PHASE_03C_COMPLETION_REPORT.md)

## Milestones Phase 03D

| ID | Mốc | Trạng thái |
|---|---|---|
| M03D.1 | Preflight 34/34, khóa registry Phase 03C | DONE |
| M03D.2 | Audit 52 controller, 1 site đủ cổng | DONE |
| M03D.3 | TraCI observer, queue/quality và minute close | DONE |
| M03D.4 | Safety Gate, native clearance, actual timeline | DONE |
| M03D.5 | Fixed-time giữ program và đầu vào S0 | DONE |
| M03D.6 | Actuated theo detector/queue | DONE |
| M03D.7 | Max-pressure có giới hạn | DONE |
| M03D.8 | HistGB H5 + H15 theo dõi, forecast-off đối chứng | DONE |
| M03D.9 | 25 paired pilot runs + 1 repeat | DONE một nút |
| M03D.10 | Phân tích KPI, fairness, forecast effect và limits | DONE |
| M03D.11 | Fault injection và suite 53/53 | DONE |
| M03D.12 | CLI live và recorded replay offline | DONE |
| M03D.13 | Báo cáo và ZIP | DONE kỹ thuật |
| M03E.1 | Kế hoạch chốt audit/cụm và ràng buộc nghiên cứu | Chờ phê duyệt |

## Phase 03D.5 và cổng 03E

| ID | Mốc | Trạng thái |
|---|---|---|
| M03D5.1 | Hai Word gốc, provenance và 53/53 regression | DONE audit |
| M03D5.2 | RTM 111 yêu cầu, 18 quyết định | DONE audit |
| M03D5.3 | Năm mô hình, design spec, Dashboard/app/Twin, UX protocol | DONE đặc tả |
| M03D5.4 | Hai nhánh, master roadmap, evidence và bàn giao | DONE audit |
| M03E.0 | Audit V2, fixture và cổng nhiều nút | Kỹ thuật đã kiểm tra, mở rộng Văn Thánh BLOCKED |
| M03E.1/.2/.3 | Routing, departure, clustering | Chờ phê duyệt và cổng nguồn |

[Master roadmap](reports/phase03d5/REVISED_MASTER_ROADMAP.md)

## Phase 03E.0

M03E0.1–M03E0.14 có Requirement ID, acceptance, tình trạng trước/sau và nguồn commit trong [ledger](reports/phase03e0/RTM_MILESTONES.csv). M03E0.5 chỉ qua gate nhiều nút tổng hợp. M03E0.13 chỉ hoàn tất tài liệu. M03E0.14 chờ người dùng nghiệm thu. 03E.1 chưa bắt đầu.

## Phase 03E.1

M03E1.1–M03E1.14 ghi tại [RTM milestone ledger](reports/phase03e1/RTM_MILESTONES.csv). Routing-only đạt kiểm thử kỹ thuật; thẻ ổn định BLOCKED, xanh nhất proxy, H15 chưa nghiệm thu pilot. Nghiệm thu 03E.1 và duyệt 03E.2 còn chờ người dùng.

## Phase 03E.2

M03E2.1–M03E2.15 theo [ma trận milestone](reports/phase03e2/RTM_MILESTONES.csv). Routing và departure đã chạy D0–D3 trên hai mạng; S1 technical checks hai phạm vi một site. D4 và calibration interval chưa qua gate. S2 toàn hành lang còn BLOCKED. 03E.3 chờ duyệt.

## Phase 03E.3

M03E3.1–15 đã bàn giao trong phạm vi có điều kiện, xem [RTM milestone](reports/phase03e3/RTM_MILESTONES.csv). AIM-12/14 partial, AIM-13 blocked. 03F.1 và 03F.2 đợi phê duyệt và điều kiện kích hoạt. 03G giữ classification/confusion, causal explainability, H15 routing holdout, H30/H60 và ETA calibration. Tách Track A, cần duyệt trước thu dữ liệu người thật.

## Phase 03F.1

M03F1.1–17 có truy xuất trong [milestones](reports/phase03f1/RTM_MILESTONES.csv). Bàn giao CMS mock/consent/appeal, offline variants, person-delay và schema. ROU-06/10 BLOCKED. Các screen Citizen và Dashboard mới có contracts/schema. Chờ GVHD chốt policy, occupancy/capacity, fairness margin, fixture an toàn và phê duyệt 03F.2.

## Phase 03F.2

Đã bàn giao 19 [milestones](reports/phase03f2/RTM_MILESTONES.csv), S3 fixture, paired comparison, fault injection và hợp đồng chỉ đọc. ROU-08/09 partial trong fixture. ROU-06/10, H5, DPLA Văn Thánh và 03G chờ phê duyệt/nguồn/gates.

## Phase 03G

M03G.1–19 đã có ledger. Model deployment, H30/H60, calibration ETA, fairness biên, D4, capacity V2, S2/S3 ngoài phạm vi pilot, định danh thật và nghiên cứu người dùng còn điều kiện mở lại. [Ledger](reports/phase03g/RTM_MILESTONES.csv) · [Blockers](reports/phase03g/REMAINING_BLOCKERS.md)

## Phase 04

M04.1–23 đã đối chiếu bản ghi. Các giới hạn giữ trong RTM và backlog Phase 05A chờ review. Giữ scope API technical console, chưa làm UI thật. [Ledger](reports/phase04/RTM_MILESTONES.csv) · [Blockers](reports/phase04/REMAINING_BLOCKERS.md)

## Nghiệm thu runtime Phase 04

Đã kiểm lại trên Windows qua launcher, Chrome, HTTP/WebSocket và SUMO. 229 kiểm thử đạt. Đã sửa worker orphan và liên kết PID/cổng launcher. Phase 05A chờ duyệt, các giới hạn nghiên cứu giữ nguyên. [Nghiệm thu](reports/phase04/PHASE_04_FINAL_ACCEPTANCE_REPORT.md)

## Phase 05A và cửa chuyển mốc

| ID | Công việc | Trạng thái | Bằng chứng hoặc điều kiện |
|---|---|---|---|
| P05A-01 | Kiểm toán nguồn, matrix và token | DONE | docs/phase05a |
| P05A-02 | SVG, thư viện mẫu và Preview cục bộ | DONE | apps/design-system, logs nghiệm thu |
| P05A-03 | Duyệt 15 icon bổ sung và nhấp P0 | PENDING APPROVAL | Chủ dự án/GVHD |
| P05A-04 | Figma và xác minh giọng Việt tại thiết bị đích | BLOCKED/PARTIAL | Kết nối được duyệt và thiết bị có giọng |
| P05B-01 | Prototype 15 màn hình | BLOCKED | Duyệt Phase 05A và chốt phạm vi |
