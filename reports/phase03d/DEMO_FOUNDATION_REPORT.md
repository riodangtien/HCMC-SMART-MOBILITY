# Chạy demo và phát lại offline

Trong root repo, dùng Python 3.12.15 từ env của dự án. Bật PATH Scripts cho phiên PowerShell nếu cần. Lệnh live in tiến độ theo mốc 600 giây mô phỏng và kết quả mỗi policy, lưu tất cả artifact theo run ID.

```powershell
$env:Path = (Join-Path (Get-Location) '.runtime/phase03c-dl/Scripts') + ';' + $env:Path
$env:OMP_NUM_THREADS = '2'
$env:OPENBLAS_NUM_THREADS = '2'
python -B -m scripts.run_signal_experiment run outputs/demo-03d --policy fixed forecast-off forecast-on --profile morning --trips 500 --seed 7201
python -B -m scripts.run_signal_experiment replay outputs/phase03d-pilot/phase03d-afternoon-forecast-on --start 1200 --end 1375 --export outputs/phase03d-demo-replay.json
```

`replay` đọc decision, actual phases, snapshots và manifest trong khoảng, giữ KPI toàn bộ run trong manifest. Chạy từ thư mục evidence đã giải nén bằng cùng giao thức thư mục khi dùng recording. Tệp output sinh từ SUMO. Dùng run-prefix hoặc thư mục riêng mỗi lần chạy. Collision, teleport, incomplete và lỗi được giữ lại để hội đồng có thể chọn kết quả nào cần xem.

Demo kiểm chứng hai policy fixed và forecast-on với seed 7101, tải 100, có 12 mốc tiến độ. Đoạn replay 1200–1375 của run chiều có 176 giây trạng thái đèn, 36 quyết định và 3 snapshot v1. §phase03d-reference-and-demo.json§ ghi kết quả checksums và số dòng.
