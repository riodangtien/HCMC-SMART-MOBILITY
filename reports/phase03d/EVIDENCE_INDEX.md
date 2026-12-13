# Chỉ mục bằng chứng Phase 03D

`PHASE_03D_EVIDENCE.zip` có bản kê SHA-256 cho từng entry. Dùng tệp `PHASE_03D_EVIDENCE.sha256` đi cùng để kiểm ZIP. Các report nằm ngoài và trong ZIP. Bằng chứng runs giữ theo run ID; có thể replay từ thư mục `runs/<run-id>` đã giải nén.

| Mục | Nội dung |
|---|---|
| `config/` | Kế hoạch pilot, lockfile/runtime, provenance bundle, registry ID và metadata artifact Phase 03C |
| `source/` | Mã observer/controller/runner/evaluation và test liên quan |
| `audit/` | Toàn bộ 52 control programs, links, detector mapping, nút khảo sát và eligibility |
| `runs/` | Manifest, input demand/instrumentation, raw tripinfo, KPI, decision, signal actual, closed minutes, snapshots và logs |
| `metrics/` | Run/pair/group KPIs, on/off intervention checks, forecast-shift/hindcast, reproducibility |
| `checks/` | Regression, suite cuối, lỗi đầu tiên, fixture và live CLI/replay, xác nhận S0 không đổi |
| `figures/` | KPI, queue/speed/fairness, forecast và timeline, heatmap hai hướng |

## Tái lập trong repo

Giữ bundle `datasets/processed/van-thanh-v2`, Phase 03C artifacts trusted và dataset đã kiểm checksum. Setup Python 3.12.15/SUMO 1.29.0 dùng lockfile của repo. Dùng thư mục mới mỗi lần. TraCI chạy loopback với quyền của môi trường.

```powershell
$env:Path=(Join-Path (Get-Location) '.runtime/phase03c-dl/Scripts')+';'+$env:Path
$env:OMP_NUM_THREADS='2'
$env:OPENBLAS_NUM_THREADS='2'
python -B -m pytest -p no:cacheprovider --basetemp outputs/phase03d-check-new
python -B -m services.signal_control.network datasets/processed/van-thanh-v2 outputs/phase03d-audit-new.json
python -B -m scripts.run_signal_experiment fixture outputs/phase03d-fixture-new
python -B -m scripts.run_signal_experiment pilot outputs/phase03d-pilot-new --fixture-report outputs/phase03d-fixture-new/fixture-result.json
python -B -m scripts.evaluate_signal_experiment outputs/phase03d-pilot-new outputs/phase03d-eval-new
python -B -m scripts.plot_signal_experiment outputs/phase03d-eval-new outputs/phase03d-figures-new
```

Đối chiếu SHA-256 network, plan, demand, signal timeline và so nội dung decisions sau khi bỏ wall latency/run ID. Phụ thuộc setup của Phase 03C có trong lockfile và bản báo cáo trước. Lịch sử Phase 02, 03AB, 03C giữ trong repo; kết quả các phase không bị ghi đè.
