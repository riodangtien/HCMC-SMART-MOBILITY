# Nhật ký kiểm thử

| Lần thực hiện | Kết quả | Ghi chú |
|---|---|---|
| Tải Python trong sandbox | FAIL | DNS Windows `11001`; tải lại dưới phê duyệt lệnh, PASS |
| Ruff lần đầu | FAIL | Dòng mã dài được sửa, lint và format PASS |
| pytest ban đầu | 2 PASS, 3 FAIL | GUI Windows không ghi stdout phiên bản, hợp nhất bằng metadata gói và mã thoát. Loopback bị chặn `WinError 10013` trong sandbox thường. |
| Kiểm thử chạy lại | 5 PASS | Chạy offline, phê duyệt theo lệnh cho loopback. Có báo cáo chi tiết và hai cặp smoke. |
| Skills discovery | PASS | `skills/list` trả 11 skill và 0 lỗi |
| Kiểm tra artefact và Git | PASS | Chỉ tracking code/docs/fixture, loại venv, cache và kết quả |

Lệnh, KPI fixture, phiên bản và điều kiện tái lập nằm trong [SMOKE_TEST_REPORT.md](reports/SMOKE_TEST_REPORT.md).

## Phase 02

Bộ hồi quy đầu vào 5/5. Bộ cuối 14/14. Kiểm tra dựng lại network, lỗi đầu vào/kết nối, cohort chưa hoàn thành, định dạng, replay và benchmark. Nấc 10.000 không đạt chất lượng, giữ file và nguyên nhân. [Chi tiết Phase 02](reports/phase02/PHASE_02_TEST_REPORT.md).

## Phase 03A–03B

14 Phase 02 tests trước sửa, 23 tests full cuối, Ruff PASS. 4 parquet tái dựng cùng hash, 10 mô hình nạp lại và 1.305.600 dự báo lặp trong dung sai. [Kiểm thử chi tiết](reports/phase03ab/PHASE_03AB_TEST_REPORT.md).

## Phase 03C · 13/12/2026

Preflight 23/23. Suite cuối 34/34 với PATH riêng của tiến trình cho env DL. Dựng lại 4/4 Parquet trùng hash, neural replay sai khác 0 m/s. Smoke artifact thực và coverage kết quả đạt. Giữ lỗi trung gian cùng log chạy lại. [Báo cáo Phase 03C](reports/phase03c/PHASE_03C_TEST_REPORT.md)

## Phase 03D · 13/12/2026

Preflight 34/34. Suite cuối 53/53, có fixture native all-red, dữ liệu stale và ngắt socket TraCI. 25 lượt pilot và 1 lượt lặp, 0 vi phạm quan sát, replay 8/8 điều kiện. [Kiểm thử và log](reports/phase03d/PHASE_03D_TEST_REPORT.md)

## Phase 03D.5 · regression audit

53 passed in 24.87s, Python 3.12.15 / SUMO-TraCI 1.29.0. Model H5/H15 và ZIP Phase 03C/03D khớp SHA. Không đổi source code. [Báo cáo audit](reports/phase03d5/PROJECT_PROGRESS_AUDIT.md)

## Phase 03E.1

67/67 trước thay đổi, 78/78 cuối kỳ. Chạy riêng route legality, ETA, choice eligibility và legacy replay. Chạy replica fixture, ngắt socket TraCI thật và đối chiếu hash, 40 run độc lập với output giữ nguyên. Xem [báo cáo test](reports/phase03e1/PHASE_03E1_TEST_REPORT.md).

## Phase 03E.2

78/78 intake và 87/87 cuối. 16 lượt primary, hai cặp S1, replica normalized và fail-stop khi đóng socket thật ở giây 60. Xem [báo cáo test](reports/phase03e2/PHASE_03E2_TEST_REPORT.md).

## Phase 03E.3

Preflight 87/87 và cuối 101/101. Ruff, chín dataset artifacts, bốn fits và replay khớp; 337/337 đoạn hợp lệ; 03E.2 v4 replay chạy PASS. [Báo cáo test](reports/phase03e3/PHASE_03E3_TEST_REPORT.md).

## Phase 03F.1

101/101 preflight, 139/139 final. Ruff PASS, schema 480 trips + 2.794 claims + 3 views, 14/14 artifact SHA khớp khi rebuild, 6/6 replay v4. [Báo cáo kiểm thử](reports/phase03f1/PHASE_03F1_TEST_REPORT.md).

## Phase 03F.2

139 trước và 163 cuối. Có 43 lượt kiểm scientific/safety receipts, hai seed tái lập, bảy schema views. Bốn fail-stop fault đúng nguyên nhân dự kiến. [Báo cáo test](reports/phase03f2/PHASE_03F2_TEST_REPORT.md).

## Phase 03G

`python -m pytest -q`: 192 PASS. `python -m scripts.pilot_phase03g`: 17/17 expected, verify replay archived và unified. PowerShell Test-Json: 924 mẫu. Contents và phạm vi ở [báo cáo test](reports/phase03g/PHASE_03G_TEST_REPORT.md).

## Phase 04

Preflight 192 PASS. Full pytest 226 PASS, một cảnh báo deprecation test client. Pilot chạy qua HTTP/WebSocket localhost, restart riêng, export kiểm checksum và ảnh Chrome thực. [Tổng hợp test](reports/phase04/PHASE_04_TEST_REPORT.md)

## Nghiệm thu runtime Phase 04

Đã kiểm lại trên Windows qua launcher, Chrome, HTTP/WebSocket và SUMO. 229 kiểm thử đạt. Đã sửa worker orphan và liên kết PID/cổng launcher. Phase 05A chờ duyệt, các giới hạn nghiên cứu giữ nguyên. [Nghiệm thu](reports/phase04/PHASE_04_FINAL_ACCEPTANCE_REPORT.md)

## Phase 05A · 14/12/2026

229 regression PASS, 1 cảnh báo deprecation từ FastAPI TestClient/Starlette. 29 kiểm Chrome Windows qua file:// và 13 ảnh. 96 SVG, 46 mẫu, 4 font, 24 cặp màu đã kiểm. [QA và minh chứng](docs/phase05a/PHASE_05A_QA_REPORT.md).

## Bảo trì sau audit · 15/12/2026

Ruff toàn repo PASS (sửa E501 ở `scripts/diagnose_phase03e0_7104.py`). `test_sumo_binaries` tìm binary qua `sumo_binary` (gói eclipse-sumo, `*_BINARY`, `SUMO_HOME`, rồi PATH), không còn phụ thuộc môi trường đã kích hoạt: trên Linux cloud với PATH tối thiểu, bản cũ FAIL, bản mới PASS. Thêm `tests/test_backend_config.py` (3 PASS) cho thứ tự ưu tiên đường dẫn lịch sử. Full suite 229+3 cần chạy lại trên Windows bằng launcher env. `scripts/fetch_historical.py --archive` với archive v1: 135/135 tệp khớp SHA-256, `reference.json` khớp `REFERENCE_SHA256`, `Settings.load()` thấy fixture và reference khi `HCMC_HISTORICAL_OUTPUTS` trỏ tới bản giải nén.
