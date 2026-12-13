# Tái lập Phase 03E.1

Chạy trong repo gốc với runtime đã khóa, native SUMO 1.29.0 và loopback. V2 và HistGB dùng artefact đã xác minh từ các Phase trước. Nếu chỉ chạy fixture, không cần V2/HistGB. Sử dụng thư mục mới để giữ lịch sử.

```powershell
$env:Path=(Join-Path (Get-Location) '.runtime/phase03c-dl/Scripts')+';'+$env:Path
$env:OMP_NUM_THREADS='2'
$env:OPENBLAS_NUM_THREADS='2'
$work='C:/Users/Admin/Documents/Codex/phase03e1-reproduce-new'
$env:MPLCONFIGDIR="$work/mpl-cache"
python -m pytest
python -m scripts.run_phase03e1 fixture $work
python -m scripts.run_phase03e1 development $work
python -m scripts.run_phase03e1 independent $work
python -m scripts.summarize_phase03e1 $work "$work/evaluation"
python -m scripts.audit_phase03e1 $work
python -m scripts.check_phase03e1_live $work
python -m scripts.diagnose_phase03e1_fixture $work
python -m scripts.demo_phase03e1 query $work origin exit --policy R2 --at 180 --replay-source "$work/independent/route-choice-fixture-v1/route-choice-fixture-v1-360-85111-R2-p75-c50"
python -m scripts.demo_phase03e1 sim $work --load 24 --seed 85131 --participation 0.25 --compliance 0.5
```

Runtimes stamp mã nguồn và checksums của run. Các pilot độc lập dùng code ở core commit, có thể so lại bằng mã bàn giao vì phần bổ sung chỉ mở lựa chọn quan sát diagnostic. Bằng chứng lặp khớp các stream khoa học, latency/wall time phụ thuộc host. ZIP có SHA-256 cho từng file trong `SHA256SUMS`. Word gốc, model weights và output của Phase trước được tham chiếu bằng hash hoặc hướng dẫn tái lập.
