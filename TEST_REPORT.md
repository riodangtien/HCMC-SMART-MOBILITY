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
