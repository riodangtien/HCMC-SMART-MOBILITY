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

## Phase 03A–03B

| ID | Quyết định | Cơ sở |
|---|---|---|
| D-019 | Giữ nguyên Phase 02, thêm chẩn đoán 10.000 chỉ kéo cutoff lên 6.300 s | Tách tác động cửa sổ; cả hai run ngoài dataset |
| D-020 | Gate nhận dữ liệu và seed khác nhau giữa run | Chốt trong phase03ab-pilot.json; giữ 3 lượt bị loại |
| D-021 | Bổ sung test chiều 2.500 seed 3105 trước fit, không đổi hai lượt chiều 5.000 thiếu chất lượng | Đủ coverage profile, load 5.000 trong test vẫn còn trống |
| D-022 | Chỉ full minute và dùng exact feature/label, không zero-fill nguồn thiếu | Audit Phase 02 cho thấy khoảng cuối dài 2 giây và 6 speed null |
| D-023 | 5 baseline CPU, 2 horizon, thống kê mô tả theo run | Không dùng test để tuning hoặc cài framework/GPU |
| D-024 | Giữ lineage, dùng Parquet và model checksum | Tái dựng byte-identical dataset và toàn bộ predictions trong dung sai |

## Phase 03C · 13/12/2026

- Chia whole-run, loại test AB và chọn bằng validation trước khi mở holdout V2. Giữ cả lượt fail, mở đợt bổ sung theo cổng mô phỏng để phủ morning 2.500 và offpeak 5.000.
- Giữ HistGB toàn mạng theo ngưỡng validation, Persistence chỉ khi tốc độ gốc hợp lệ. Chạy LSTM/STGCN quy mô 64 cạnh trên CPU, DCRNN/GRU và controller ở mức nghiên cứu hoặc thiết kế tiếp.
- Chỉ số graph và mẫu số holdout công bố cùng sai số. Không xem MAE là kết quả can thiệp.

[Registry và lựa chọn](reports/phase03c/MODEL_SELECTION_REPORT.md)

## Phase 03D · 13/12/2026

- Giữ network S0. Audit chỉ xác nhận `2146838337` đủ hai pha protected và detector. Dùng native sequence và điều chỉnh duy nhất remaining duration xanh, monitoring actual mỗi giây.
- Pilot 25 lượt ghép và 1 lặp. Pressure sử dụng equal-turn và unit-discharge proxies. Mỗi cặp giữ inputs giống nhau, chấp nhận giữ kết quả bất lợi.
- Vẫn ghim HistGB 03C. Một cạnh downstream có speed, penalty forecast triệt tiêu giữa hai pha. Không retune từ pilot này.
- Dùng 5 case mô tả, không mở cụm với 51 site chưa đủ audit. Research Defense Mode bắt đầu bằng CLI/replay và nguồn thật từ mô phỏng.

[Phase 03D](reports/phase03d/PHASE_03D_COMPLETION_REPORT.md)

## Phase 03D.5 · đối chiếu nguồn trực tiếp

- Người dùng nghiệm thu kỹ thuật Phase 03D giới hạn. Thiết kế hai nhánh bảo toàn đầu ra thiết kế/UX theo ĐC và nguyên mẫu chức năng local-first.
- RD-08 được cập nhật bằng bản BC đã tìm thấy trong Downloads. Bảng 3.3 và Sơ đồ 3.5 ghi cả hai cơ chế CMS; chưa chọn thứ tự ưu tiên khi xung đột. Bảng 4.10 ba lớp, Bảng 5.1 bốn mức giao thông và P0–P4 tách schema.
- 03E chưa triển khai. Đề xuất audit remap J1–J7 và chốt nguồn trước mở cụm, giữ v2 và đầy đủ pilot bất lợi. Phần học thuật, chuẩn dữ liệu và policy còn mở trong D5-01–D5-18.

[Sổ mâu thuẫn](reports/phase03d5/RESEARCH_CONFLICTS_AND_DECISIONS.md)

## Phase 03E.0

| ID | Quyết định |
|---|---|
| E0-01 | Giữ nguồn Word, Git intake, lock, HistGB và dữ liệu lịch sử có hash. |
| E0-02 | Chỉ đủ một TLS tại V2; không đánh đồng gần về hình học với cùng node hoặc kết nối trực tiếp. |
| E0-03 | Dùng fixture riêng và per-site gate; không tạo Văn Thánh V3 khi thiếu nguồn. |
| E0-04 | Tách dự báo có support movement, giữ trọng số đăng ký, kiểm tra holdout V2 riêng. |
| E0-05 | Capacity/occupancy là tham số fixture. Hiện trường V/C và TTI vẫn unknown. |
| E0-06 | 12 cohort độc lập, 60 runs, báo cận censoring và từng kết quả bất lợi. |
| E0-07 | Chốt một owner TraCI, monitor thực, native fallback và fail-stop. |
| E0-08 | Catalog/replay v2 có kiểm hash, hỗ trợ v1 theo chế độ đọc. |
| E0-09 | Chuẩn bị Track A, chưa tuyển hoặc thu thập. |
| E0-10 | Dừng ở nghiệm thu 03E.0. Mở 03E.1 cần phê duyệt. |

## Phase 03E.1

| Mã | Quyết định |
|---|---|
| E1-01 | Giữ nguyên Word, V2, lock, HistGB và bằng chứng Phase 03E.0. |
| E1-02 | Graph có hướng theo lane connection, vClass và guards OSM; A*/Yen có budget. |
| E1-03 | Định tuyến theo snapshot tại query; zero tốc độ có penalty ghi rõ. |
| E1-04 | HistGB pin trên V2, fallback theo cạnh. Fixture không chạy model V2. |
| E1-05 | ETA theo cohort/censoring; ổn định BLOCKED, xanh proxy chiều dài. |
| E1-06 | TraCI giữ destination, stop, lane-current/turn, cooldown và fail-stop. |
| E1-07 | 40 run ghép cặp, tách participation/compliance và hai mạng. |
| E1-08 | Giữ kết quả bất lợi, đo concentration và branch queues riêng. |
| E1-09 | S2-ROUTING-PILOT và replay v3, S2 đầy đủ còn planned. |
| E1-10 | Dừng 03E.1; Track A giữ chuẩn bị, 03E.2 chờ duyệt. |

## Phase 03E.2

| ID | Quyết định |
|---|---|
| E2-01 | Bảo toàn Word, V2, weights và các evidence ZIP trước. |
| E2-02 | Fixed schedule và schedule delay theo nhóm chỉ là giả định synthetic. |
| E2-03 | Phương án gốc luôn hợp lệ khi cửa sổ cho phép; hợp đồng v4 tách trạng thái. |
| E2-04 | Reference seed tách; H5 causal gate, D4/H15 routing và interval còn giới hạn. |
| E2-05 | Generalized cost theo giây, ngưỡng đăng ký, tách arrival/shift và censoring. |
| E2-06 | S2 tích hợp cấp một nút V2/fixture; toàn hành lang BLOCKED. |
| E2-07 | Duy trì cohort/OD/type/stops, p/c độc lập, cùng cohort so sánh. |
| E2-08 | Tách D0–D3, ghi peak thứ cấp, fairness và kết quả bất lợi. |
| E2-09 | Catalog/replay v4 cùng demo và Track A chuẩn bị; công trình liên quan đã kiểm nguồn. |
| E2-10 | Dừng trước Phase 03E.3. |

## Phase 03E.3

| Quyết định | Nội dung |
|---|---|
| E3-01 | Giữ nguyên 111 yêu cầu, kho bằng chứng và model đã khóa. |
| E3-02 | Toàn run, preprocessing train-only, chọn k theo nhiều chỉ số validation. |
| E3-03 | A cấp chuyến tổng hợp. Outcome D3 giữ riêng cho hậu nghiệm. |
| E3-04 | B dùng proxy 60 phút; AIM-13 V/C 24 giờ blocked. |
| E3-05 | C dùng registry theo hướng và hai không gian shape/magnitude riêng. |
| E3-06 | Giữ độ nhạy scaler của B và khác biệt representation của C trong nghiệm thu. |
| E3-07 | Registry mô tả nghiên cứu, interface Dashboard hạ tầng và Citizen lựa chọn cá nhân. |
| E3-08 | Record/replay tách riêng fit mới, registry JSON giữ thứ tự cột train. |
| E3-09 | Track A dự kiến, H15/H30/H60 và ETA thuộc gate mới; CMS và DPLA chưa triển khai. |
| E3-10 | Bàn giao local, dừng Phase 03E.3. |

## Phase 03F.1

| ID | Quyết định |
|---|---|
| F1-01 | Khóa giao thức và bảo toàn 111 ID cùng bằng chứng lịch sử. |
| F1-02 | Scope một chuyến synthetic, đối chiếu Word và hình. |
| F1-03 | Reference Decimal, F missing giữ bất định, các version experimental tách riêng. |
| F1-04 | P0 nhiệm vụ riêng với U; giữ cả ngưỡng raw và ma trận, ưu tiên chính thức chờ GVHD. |
| F1-05 | Trace tiếng Việt lấy từ components và trạng thái, không có hồ sơ người. |
| F1-06 | Person-delay theo occupancy tổng hợp, cutoff ghép cặp, censored lower bound riêng. |
| F1-07 | Session no-store, thu hồi/hết hạn purge, mock correction đúng chuyến. |
| F1-08 | Báo kết quả bất lợi, non-inferiority chưa thông qua. |
| F1-09 | Schema, token và demo nội bộ; Citizen current trip, Dashboard aggregate. |
| F1-10 | DPLA readiness thôi, dừng trước Phase 03F.2. |

## Phase 03F.2

| ID | Quyết định |
|---|---|
| F2-01 | Xác minh 03F.1 ZIP/source/139 regression/14 rebuild, giữ 111 ID. |
| F2-02 | Đối chiếu hai Word và công trình làn động có nguồn. |
| F2-03 | CMS tham chiếu có bốn variants, P0 riêng, guest/planner cơ bản. |
| F2-04 | Hai diễn giải off, chỉ nghiên cứu. |
| F2-05 | Mạng tổng hợp riêng, ba làn mỗi hướng và một làn được quản lý. |
| F2-06 | H15 theo lịch synthetic, capacity riêng, mẫu số lưu lượng người. |
| F2-07 | Warning 180 s, lane/via trống, đèn vào đỏ, readback và fail-stop. |
| F2-08 | Một TraCI owner, signal pressure không đọc cấp CMS. |
| F2-09 | Cutoff tăng chung trước holdout, matched 15 runs, giữ adverse. |
| F2-10 | Tiêm lỗi riêng, không đưa FAILED vào claims hiệu quả. |
| F2-11 | Contract chỉ đọc, replay/plots có lineage. |
| F2-12 | Bàn giao cục bộ, dừng trước 03G. |

## Phase 03G

G-01–G-19 ghi theo từng milestone. Dùng ngưỡng nhãn mô phỏng 0,50/0,75 và ngưỡng từ chối 0,60. Pilot H15 tách biệt với D4. Đổi phiên bản hoặc bật module phải qua validation graph/policy/lineage. Khoảng ETA và biên fairness còn chờ evidence bổ sung. [Ledger quyết định](reports/phase03g/RTM_MILESTONES.csv)

## Phase 04

P04-01–P04-23 được ghi theo từng liên kết nguồn. Quyết định chủ đạo gồm SQLite WAL, worker/process lease đơn, JSONL live + recorded riêng, guard ETA halting, Swagger assets local và mock consent. [Ledger](reports/phase04/RTM_MILESTONES.csv)

## Nghiệm thu runtime Phase 04

Đã kiểm lại trên Windows qua launcher, Chrome, HTTP/WebSocket và SUMO. 229 kiểm thử đạt. Đã sửa worker orphan và liên kết PID/cổng launcher. Phase 05A chờ duyệt, các giới hạn nghiên cứu giữ nguyên. [Nghiệm thu](reports/phase04/PHASE_04_FINAL_ACCEPTANCE_REPORT.md)

## Phase 05A

| ID | Quyết định | Kiểm chứng |
|---|---|---|
| P05A-D01 | Giữ HEX và font gốc. Token bố cục, semantic theme và tương phản dùng vai trò riêng | Token JSON, 24 cặp màu |
| P05A-D02 | 33 icon theo nguồn và 15 đề xuất có lý do, chờ duyệt | Icon inventory, XML, Preview |
| P05A-D03 | Giữ thông số P0 1 Hz trong đặc tả và render tĩnh ở Preview | Motion Guidelines, reduced motion |
| P05A-D04 | Bàn giao cục bộ khi thiếu Figma, mỗi màn hình giữ phân loại dữ liệu Phase 04 | Figma Guide, Screen Catalog |
| P05A-D05 | Khóa hành động khi lái hoặc chưa biết xe đã dừng, giọng đọc chỉ chạy local | Chrome browser-verification |
| P05A-D06 | Lớp bề mặt Soft UI (token v1.1.0) theo bản mẫu chủ dự án cung cấp; giữ màu, font, icon 05A; không chép mã bản mẫu vì giấy phép UNKNOWN | Phụ lục Soft UI, 30 cặp màu, Chromium sáng/tối/mobile |

## Phase 05B

| ID | Quyết định | Kiểm chứng |
|---|---|---|
| P05B-D01 | Prototype HTML cục bộ dùng chung `soft-ui.css`, không Figma; dữ liệu DEMO riêng cho prototype | check_phase05b, Chromium |
| P05B-D02 | Mỗi panel/màn hình gắn nhãn nguồn DEMO, RECORDED REPLAY, UNAVAILABLE, BLOCKED hoặc DEFERRED; phần thiếu hiển thị trạng thái thay vì số đoán | Báo cáo prototype 05B |
| P05B-D03 | Khóa "Áp dụng" ngoài mô phỏng (D2) và thao tác chi tiết khi đang di chuyển hoặc chưa xác nhận dừng (C4) | Playwright: khóa/mở đúng |
| P05B-D04 | Backend phục vụ `apps/` tại `/ui` cùng origin; giao diện tự dùng API thật khi có backend, giữ DEMO khi mở `file://`; không mở CORS | test_product_ui_is_served_same_origin, Chromium |

## Phase 06

| ID | Quyết định | Kiểm chứng |
|---|---|---|
| P06-D01 | Batch xác nhận đi qua `POST /v1/runs` của backend Phase 04, 30 seed ghép cặp 96001–96030, hai thí nghiệm V2 và fixture, kế hoạch máy đọc được phải FROZEN mới chạy | tests/test_phase06_batch.py |
| P06-D02 | Phân tích theo cặp seed: bootstrap CI, Wilcoxon, Holm; non-inferiority bị chặn khi chưa có biên GVHD | tests/test_phase06_batch.py |
| P06-D03 | Digital Twin 3D chạy trên trình duyệt bằng three.js đóng gói cục bộ, thay Unity (chủ dự án chọn 2026-12-15) | /ui/twin/, test_twin_page_loads_without_errors |

## Phase 05C và 07

| ID | Quyết định | Kiểm chứng |
|---|---|---|
| P05C-D01 | Phản ánh sự cố chỉ là MOCK: cần phiên mock, chặn PII trong mô tả, kiểm đoạn đường, không chuyển ra ngoài | test_mock_incident_flow |
| P05C-D02 | Migration SQLite theo bậc (v1 → v2), nâng cấp tại chỗ không mất run | test_phase04_database_upgrades_in_place |
| P05C-D03 | `kpi_summary` thêm `vehicle_delay_basis`; S0/S1 V2 dùng SUMO timeLoss và ghi rõ định nghĩa | test_kpi_summary_names_vehicle_delay_basis |
| P07-D01 | `/ui/` là cửa vào hệ thống; chế độ trình bày chạy cặp SUMO thật và chỉ coi một cặp seed là minh họa | Chromium |
| P07-D02 | Camera công khai của Sở Xây dựng TP.HCM (giaothong.hochiminhcity.gov.vn) chỉ để hiển thị: tối đa 8 camera trong 1,8 km quanh Văn Thánh, mỗi ảnh lấy tối đa 1 lần/15 s (qua backend, hoặc trình duyệt người xem tải thẳng từ trang nguồn khi backend bị từ chối), giữ trong bộ nhớ, không lưu; camera chọn theo danh sách rà soát `simulation/configs/public-cameras.json` vì trang nguồn không có tọa độ, không dùng cho KPI hay huấn luyện; nhãn OBSERVED. Đếm xe hay hiệu chỉnh từ camera cần văn bản cho phép của Sở. Tắt bằng `HCMC_PUBLIC_CAMERAS=0` | Người dùng chọn trên thẻ quyết định 2026-12-15 |
| P07-D03 | Bản dùng thật cho máy chủ và mạng nội bộ trường (không internet): khi backend chạy không hiện số DEMO; tài khoản thật (scrypt, khóa tạm, vai trò người dân/người điều hành) thay phiên mock trên mạng nội bộ; chế độ LAN chỉ nhận địa chỉ riêng, giới hạn theo từng máy; người điều hành mới được chạy SUMO và xử lý phản ánh. Hướng dẫn: `reports/phase07/CAMPUS_DEPLOYMENT_GUIDE.md` | Người dùng chọn trên thẻ quyết định 2026-12-15 |
| P07-D04 | Màn C11 "Đi thử giờ kẹt xe": người dân đi theo tuyến quen trên mạng Văn Thánh V2 thật (OSM), app báo đoạn kẹt phía trước và gợi ý đường dài hơn nhưng nhanh hơn (chỉ gợi ý khi tiết kiệm ≥ 30 s và ≥ 10%). Kẹt xe lấy từ bản đồ kẹt xe công khai của Sở Xây dựng (HTDPAjax.GetLocationAlert, đọc tối đa 1 lần/120 s, chỉ giữ trong bộ nhớ, không lưu, không dùng cho KPI); khi bản đồ không có vùng kẹt trên mạng thì dùng phút kẹt nhất của một lượt SUMO đã chạy, ghi rõ MÔ PHỎNG. Người đi là kịch bản; thời gian là ước tính theo tốc độ của ảnh chụp đó, chưa hiệu chỉnh. Mã: `services/backend/tripsim.py`, `services/backend/jams.py` | Người dùng chọn "Kẹt xe thật, thiếu thì dùng SUMO" trên thẻ quyết định 2026-12-23 |
| P07-D05 | Mở rộng C11 ra toàn TP.HCM: đồ thị đường lớn (motorway → tertiary và nhánh nối, không hẻm) tải một lần từ OpenStreetMap qua Overpass trong ranh giới hành chính TP.HCM (`scripts/build_city_roads.py`, dữ liệu gitignored, nguồn ghi ở `datasets/metadata/hcmc-city-roads.json`); bộ tìm tuyến A* riêng (`services/city/`), không dùng SUMO. Kẹt xe toàn TP lấy từ bản đồ kẹt xe công khai của Sở (như P07-D04). Tốc độ đường thoáng là giả định theo loại đường (thời gian là cận dưới). SUMO giữ ở Văn Thánh làm chế độ mô phỏng dự phòng | Người dùng chọn "Tuyến + kẹt thật toàn TP, SUMO giữ" trên thẻ quyết định 2026-12-23 |
