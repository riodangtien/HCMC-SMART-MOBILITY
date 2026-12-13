# Tái lập bằng chứng Phase 03E.0

Chạy trong repo gốc với runtime Python 3.12.15 đã khóa và SUMO 1.29.0. Mạng fixture tái lập ngoại tuyến từ các node/edge/connection riêng. HistGB holdout cần đúng artifact Phase 03C đã giữ trong repo gốc. Áp dụng các addon của repo theo AGENTS. Tránh ghi đè lên thư mục kết quả đã tồn tại.

```powershell
$env:Path=(Join-Path (Get-Location) '.runtime/phase03c-dl/Scripts')+';'+$env:Path
$env:OMP_NUM_THREADS='2'
$env:OPENBLAS_NUM_THREADS='2'
$work='C:/Users/Admin/Documents/Codex/phase03e0-reproduce-new'
python -m pytest
python -m scripts.run_phase03e0 fixture $work
python -m scripts.run_phase03e0 development $work
python -m scripts.run_phase03e0 validation $work
python -m scripts.run_phase03e0 independent $work
python -m scripts.run_phase03e0 faults $work
python -m scripts.phase03e0_disconnect $work
python -m scripts.reproduce_phase03e0 $work
python -m scripts.demo_phase03e0 $work --at 120
python -m scripts.audit_phase03e0 gis "$work/evidence"
python -m scripts.audit_phase03e0 historical "$work/evidence"
python -m scripts.diagnose_phase03e0_7104 "$work/evidence"
python -m scripts.audit_phase03e0 pilot "$work/evidence" --work $work
python -m scripts.phase03e0_v2_holdout "$work/v2-holdout"
```

Trong ZIP, `work` giữ các stage và fixture; `source` chứa mã thay đổi, dependency lock và các module mô phỏng được tái sử dụng. Các file Phase 03D, model artifacts và Word gốc dùng phiên bản đã có ở repo, không nhân bản vào ZIP. Manifest có hash nguồn lịch sử. Đối chiếu `SHA256SUMS` trong ZIP hoặc `PHASE_03E0_EVIDENCE.sha256` bên ngoài. Dùng `Get-FileHash PHASE_03E0_EVIDENCE.zip -Algorithm SHA256`.
