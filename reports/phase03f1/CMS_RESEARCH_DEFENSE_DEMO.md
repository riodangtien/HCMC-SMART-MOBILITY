# Demo và tái lập

Chạy ở repo bằng Python runtime sẵn có. `$history` trỏ PHASE_03E2/work và `$evidence` là đích mới hoặc folder work/experiments trong ZIP. Các tùy chọn CLI chỉ nhận ID ca số và giá trị hợp lệ, không hỏi hồ sơ người.

```powershell
python -m scripts.run_phase03f1 demo --case 12 --occupancy 1 --urgency scheduled_care --response accepted --claim-state expired --appeal-occupancy 3 --revoke --export case-research.json
python -m scripts.run_phase03f1 demo --case 12 --policy CMS_RESEARCH_NO_F_V1 --response fixed_schedule --expire
python -m scripts.run_phase03f1 run $history $evidence
python -m scripts.run_phase03f1 delay $evidence
python -m scripts.run_phase03f1 verify $evidence
python -m scripts.run_phase03f1 rebuild $history $evidence
python -m scripts.run_phase03f1 benchmark $evidence benchmark.json
python -m pytest -q
```

`demo --help` liệt kê điều chỉnh mode, context, response, urgency, accessibility và occupancy. Output trả cả bốn variants, reason và trọng số. `run` xuất CSV/JSON thí nghiệm A–E; `verify` xác minh bytes đã ghi; `rebuild` tính mới trong thư mục riêng và so digest; `delay` đọc so sánh lịch sử đã ghi. Kịch bản demo lưu ở `demo.log` và `demo-current-trip.json`. UTF-8 bắt buộc ở output CLI để giữ giải thích tiếng Việt cả khi Windows dùng cp1252.
