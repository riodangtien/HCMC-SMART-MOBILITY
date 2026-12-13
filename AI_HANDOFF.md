# Bàn giao AI · Phase 03D

Repo `C:/Users/Admin/Documents/Codex/HCMC-SMART-MOBILITY`, nhánh main. Lấy commit bàn giao bằng `git rev-parse HEAD`. Đọc AGENTS, PROJECT_STATUS, TASK_BACKLOG và `docs/RESEARCH_SCOPE_DECISIONS.md`. Phase 03C đã được người dùng nghiệm thu.

- `services/signal_control` và `scripts/run_signal_experiment.py` thêm điều khiển loopback. Một site `2146838337` đủ audit, giữ 51 site native. Safety Gate chỉ cho đổi remaining duration của pha xanh. Đo actual timeline từng giây.
- `simulation/configs/phase03d-pilot.json` khóa 5 case và 5 policy. Bằng chứng `outputs/phase03d-pilot`, `outputs/phase03d-evaluation-ready`, `outputs/phase03d-figures-ready`. 25 lượt + 1 lặp, completion 100%, 0 violation, 0 vehicle collisions, 2 teleports S0 dense. Suite 53/53 (trước sửa 34/34).
- Registry HistGB `7209a8cd27fc5d00395d8ee0f1226ff2d74880e6d5c124815ed23446f9545b8d`. Dataset `traffic03c-v2-d5f271f0b4b27868`. Dùng artifact trusted và giữ Phase 03C; không fit lại.
- Forecast-on/off giống nhau ở tất cả cặp pilot. Term duy nhất có speed downstream triệt tiêu giữa hai pha. Kịch bản chiều 2.500 làm tăng thời gian toàn cohort khoảng 7,44% với pressure và forecast-on so với S0. Kết quả đầy đủ có các hướng thực nghiệm khác chiều.
- Phase 03E chờ phê duyệt. Chốt địa bàn, phase/crossing, storage, turning ratios, observable forecast và plan nhiều seed. Công việc chỉ trong SUMO, chưa mở S2/S3, VNeID thật, dữ liệu cá nhân, 120 lượt chính, Dashboard hoàn chỉnh hoặc Unity.

[Phase 03D](reports/phase03d/PHASE_03D_COMPLETION_REPORT.md) · [Chỉ mục](reports/phase03d/EVIDENCE_INDEX.md) · [Phase 03C](reports/phase03c/PHASE_03C_COMPLETION_REPORT.md)
