# Tái lập Phase 03E.3

Tại repo đúng commit bàn giao, kích hoạt runtime sẵn có Python 3.12.15. Trong PowerShell, định nghĩa `$phaseOutputs` là thư mục chứa PHASE_03E0/1/2 và đặt `$new` là đích mới. `$old` trỏ đến work đã giải nén trong gói 03E.3. Gói có dataset/registry dẫn xuất, đủ chạy fit/replay. Rebuild từ dữ liệu gốc cần PHASE_03E2/work và các nguồn lịch sử tham chiếu. Các lệnh viết vào đích mới và yêu cầu phiên bản thư viện theo repo.

```powershell
$env:OMP_NUM_THREADS = '2'
$env:OPENBLAS_NUM_THREADS = '2'
python -m scripts.run_phase03e3 replay "$old/datasets" "$old/models/A-shape"
python -m scripts.run_phase03e3 compare "$old/models/B-shape"
python -m scripts.run_phase03e3 fit "$old/datasets" "$new/models" --model all
python -m scripts.run_phase03e3 fit "$old/datasets" "$new/demo-A" --model A --algorithm ward --k 5 --seed 87219
python -m scripts.build_phase03e3 "$phaseOutputs/PHASE_03E2/work" "$new/datasets"
python -m scripts.audit_phase03e3_sources "$phaseOutputs" "$new/datasets" "$new/audit"
python -m scripts.visualize_phase03e3 "$new/datasets" "$new/models" "$new/visuals"
python -m pytest -q
```

`check_phase03e3` nhận một bản sao mới của work nghiệm thu (lần đầu chưa có thư mục verification) và đường dẫn e2 work. Nó sinh riêng dữ liệu/fit mới rồi so SHA và chạy v4 verifier. Dùng `SHA256SUMS` cho từng tệp và `PHASE_03E3_EVIDENCE.sha256` cho ZIP. Kết quả ghi benchmark là mẫu đo cục bộ, các số thời gian thay đổi. `work/audit` giữ chỉ mục nguồn và thống kê, không gói nguồn Word, identity hoặc SUMO raw lịch sử.
