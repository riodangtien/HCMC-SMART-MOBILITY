# Tái lập Phase 03G

Giữ lock dự án hiện hành và Python 3.12.15, SUMO 1.29.0. Lệnh từ thư mục repo; chỉnh các biến theo vị trí giải nén. Chuẩn bị các thư mục artifact lịch sử theo path trong `services/unified/common.py`, 03E.2 reference và 03F.2 fixture theo gói trước. Kết quả reproducible cần khớp hash mạng, dataset và frozen models. Bản source history và config đã được đánh dấu trong manifest. Môi trường này dùng interpreter `.runtime/phase03c-dl/Scripts/python.exe`.

```powershell
$env:OMP_NUM_THREADS = '2'
$env:OPENBLAS_NUM_THREADS = '2'
python -m pytest -q
python -m scripts.study_phase03g_models horizons $new/horizons
python -m scripts.study_phase03g_models classification $new/classification
python -m scripts.study_phase03g_models explain $new/explain
python -m scripts.run_phase03g_routing $new/h15
python -m scripts.pilot_phase03g $new/integration $prior
python -m scripts.analyze_phase03g $new $prior
```

`$new` là work directory mới, `$prior` là thư mục outputs chứa PHASE_03E2, 03E3 và 03F2. Chạy từ môi trường đã khóa, giữ seed đăng ký và các tham số bằng hash. Mô hình mới chỉ mở ứng viên ở test sau khi khóa validation. So sánh các file khoa học theo checksum, benchmark và timestamps theo phạm vi hoặc dung sai, không đòi cùng byte cho clock, log kết nối hay process PID. Phát lại và export theo `RESEARCH_DEFENSE_INTEGRATION_REPORT.md`.

Gói ZIP có manifest SHA cho từng file và SHA riêng cho cả gói. `work/intake.json` kiểm kê Word ở cấp digest, mô hình và bằng chứng gốc. ZIP giữ bằng chứng synthetic/provisional, không có tài liệu Word gốc. Mô hình candidate joblib chỉ nên nạp trong môi trường tin cậy và sau kiểm SHA.
