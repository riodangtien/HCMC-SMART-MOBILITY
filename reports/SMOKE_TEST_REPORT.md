# Báo cáo smoke test

**Kết quả:** `pytest` 5/5 pass trong 5,57 giây. Ruff lint pass và `ruff format --check` xác nhận 4 tệp đúng định dạng. Nghiệm thu offline sau khi có cache và dùng phê duyệt theo lệnh cho TraCI loopback.

| # | Tiêu chí | Kết quả | Bằng chứng |
|---:|---|---|---|
| 1 | Python riêng | PASS | 3.12.15 x64, interpreter `.venv` và base prefix trong `.runtime` của repo |
| 2 | Import khoa học | PASS | NumPy/Pandas/SciPy/scikit-learn và baseline CPU fixture |
| 3 | Git | PASS | Repo nhánh main, commit local, working tree sạch khi smoke đối chứng chuẩn hóa |
| 4 | pytest | PASS | `5 passed in 5.57s` |
| 5 | Ruff | PASS | `All checks passed!` và 4 tệp đúng format |
| 6 | SUMO headless | PASS | SUMO 1.29.0, 64 bước của mạng thử |
| 7 | TraCI | PASS | Giao thức 22, đọc xe và tiến 64 bước qua loopback |
| 8 | Mạng và tín hiệu | PASS | netconvert dựng mạng, signal ID `center`, đủ 8 xe hoàn thành |
| 9 | GeoJSON | PASS | GeoPandas đọc EPSG:4326, geometry hợp lệ, chuyển CRS và đo được chiều dài |
| 10 | Tái lập cùng seed | PASS | Hai run clean cùng hash, chênh lệch bốn chỉ số bằng 0 |
| 11 | KPI lưu/đọc lại | PASS | CSV, JSON, Parquet cùng nội dung khi đọc. Run ID trùng bị từ chối. |
| 12 | Skill | PASS | Codex `skills/list` trả 11 skill repo, 0 lỗi load |
| 13 | Kết nối MCP mới | N/A | Không thêm MCP Phase 01. Node REPL hiện có trả `42`. |
| 14 | Phạm vi ghi tác động | PASS | Các thay đổi dự án giới hạn ở repo mới và đầu ra; SHA-256 ba DOCX giữ nguyên trước/sau. Không quét hoặc mở các repo hiện có. |
| 15 | RAM/đĩa trước/sau | PASS | Số byte trong `HARDWARE_BENCHMARK.md` |

Các lệnh chạy tại gốc repo.

```powershell
$env:UV_OFFLINE = '1'
./scripts/setup.ps1
uv --no-config run --offline --locked --no-sync --group simulation ruff check scripts tests
uv --no-config run --offline --locked --no-sync --group simulation ruff format --check scripts tests
uv --no-config run --offline --locked --no-sync --group simulation python -m pytest -q
uv --no-config run --offline --locked --no-sync --group simulation python -m scripts.run_smoke --seed 42 --run-id rerun-a
uv --no-config run --offline --locked --no-sync --group simulation python -m scripts.run_smoke --seed 42 --run-id rerun-b
uv --no-config run --offline --locked --no-sync --group simulation python -m scripts.compare_runs outputs/rerun-a/manifest.json outputs/rerun-b/manifest.json
```

Dùng run ID mới khi chạy lại. Repo lưu bằng chứng dưới `outputs/phase01-pytest.log`, `outputs/phase01-clean-a/`, `outputs/phase01-clean-b/` và `outputs/phase01-clean-comparison.json`. Working tree sạch khi chạy hai manifest tại commit `f2091ed5a84f8b314e4472a553157de28379ff40`. Cả hai cùng input hash `9f082ff006707c8897226b6311c30b05ae41acc4df44c843017eaf9b7cf7c93f`.

| KPI của fixture | A | B |
|---|---:|---:|
| Số xe dự kiến / hoàn thành | 8 / 8 | 8 / 8 |
| Chuyến chưa đến đích | 0 | 0 |
| Thời gian chuyến trung bình (s) | 39,375 | 39,375 |
| Tổng timeLoss (s) | 144,03 | 144,03 |
| Tổng waitingTime (s) | 121,0 | 121,0 |

Kiểm thử lỗi cap hai bước giữ manifest `failed` và trường lỗi, không sinh KPI thành công. `sumo-gui --version` có mã thoát 0 và version xác minh qua package. Chưa kiểm thử GUI tương tác. Các KPI trên chỉ thuộc mạng hư cấu, không đưa vào kết quả nghiên cứu.

Lần sandbox thường bị chặn DNS khi tải và bị từ chối socket `WinError 10013`. Lần sau chạy dưới phê duyệt cho từng lệnh, không thay đổi cấu hình sandbox, hệ thống hoặc firewall.
