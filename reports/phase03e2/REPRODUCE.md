# Tái lập Phase 03E.2

Dùng repo gốc, Python 3.12.15 và SUMO 1.29.0 đã khóa. Dùng thư mục mới; file cũ giữ nguyên.

```powershell
$env:Path=(Join-Path (Get-Location) '.runtime/phase03c-dl/Scripts')+';'+$env:Path
$env:OMP_NUM_THREADS='2'
$env:OPENBLAS_NUM_THREADS='2'
$work='C:/Users/Admin/Documents/Codex/phase03e2-reproduce-new'
$env:MPLCONFIGDIR="$work/mpl-cache"
python -m pytest
foreach ($s in @('fixture','development','reference','validation','independent','sensitivity','s1-single')) {
    python -m scripts.run_phase03e2 $s $work
    if ($LASTEXITCODE -ne 0) { break }
}
python -m scripts.diagnose_phase03e2_fixture_s1 $work
python -m scripts.summarize_phase03e2 $work "$work/evaluation"
python -m scripts.check_phase03e2_live $work
python -m scripts.demo_phase03e2 query $work origin short-in short-out exit --depart 2410 --flex 30 --mode D3
python -m scripts.demo_phase03e2 live $work --load 30 --seed 86131 --departure --no-routing --participation 0.5 --compliance 1 --flex 15
```

Gói lưu stage logs, manifest, nguyên bản/điều chỉnh, JSONL, CSV, figure và hash nguồn; không nhân bản Word hay weights. Các lượt cùng seed dùng cố định graph, original demand, cutoff và signal policy trong từng experiment. Xác minh `SHA256SUMS` trong ZIP và chữ ký SHA-256 bên ngoài. Lỗi cố ý/trước khi sửa được giữ riêng theo path.
