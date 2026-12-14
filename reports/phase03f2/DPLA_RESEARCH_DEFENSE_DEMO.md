# Demo nghiên cứu và hướng dẫn tái lập

```powershell
python -m scripts.run_phase03f2 build $network
python -m scripts.run_phase03f2 live $network $newRun --arm S3-FIXTURE --seed 94202 --load peak
python -m scripts.run_phase03f2 live $network $altRun --arm S3-FIXTURE --seed 94101 --policy DPLA_RESEARCH_REFERENCE_V1_RATIO_HELD
python -m scripts.run_phase03f2 replay $recorded --events-only
python -m scripts.run_phase03f2 compare $s2 $s3
python -m scripts.run_phase03f2 primary $network $newIndependent
python -m scripts.run_phase03f2 sensitivity $network $newSensitivity
python -m scripts.run_phase03f2 faults $network $newFaults
python -m scripts.report_phase03f2 $work $activeRepeat $newVisuals --additional-repeat $inactiveRepeat
python -m pytest -q
```

Dùng runtime Python cùng SUMO 1.29.0. $network là thư mục dpla-lab-v1 và đích build mới, $recorded là folder chứa manifest. Để bật/tắt chọn S3-FIXTURE hoặc S3-DPLA-OFF. Fault CLI hỗ trợ stale, incident, disconnect và ca đã đăng ký. Lệnh verify qua replay phân biệt LIVE SIMULATION và RECORDED REPLAY, read hash trước khi đọc. Mỗi run có CSV và JSON. So ghi nhận không đòi mở SUMO. Đây là SYNTHETIC RESEARCH SIMULATION.
