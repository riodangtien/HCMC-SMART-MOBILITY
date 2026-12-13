# Bàn giao AI · Phase 03C

Repo `C:/Users/Admin/Documents/Codex/HCMC-SMART-MOBILITY`, nhánh main. Dùng `git rev-parse HEAD` cho commit bàn giao. Đọc AGENTS, PROJECT_STATUS, TASK_BACKLOG và `docs/RESEARCH_SCOPE_DECISIONS.md`.

- Dataset `traffic03c-v2-d5f271f0b4b27868` ở `outputs/phase03c-dataset-v2`, 18/7/5 run và 888.110 dòng. Test V1 loại khỏi V2. Hai kế hoạch seed và coverage ở `simulation/configs/phase03c-v2-*`. Bản dựng lại khớp 4/4 SHA-256.
- Train chọn qua validation. Registry offline `7209a8cd27fc5d00395d8ee0f1226ff2d74880e6d5c124815ed23446f9545b8d` trong `outputs/phase03c-models-v2-ready`. Chỉ nạp artifact đáng tin do local training tạo. HistGB cho toàn mạng, Persistence fallback với tốc độ hợp lệ; không biết tốc độ trả UNKNOWN.
- Báo cáo `outputs/phase03c-evaluation-ready` và hình `outputs/phase03c-figures`. Holdout toàn mạng có 143.543/116.914 khóa. Khóa tám mô hình H5/H15 có 4.555/3.074, dense chỉ có H5. Ứng viên neural chạy subgraph 64 cạnh. Ablation graph chưa cho lợi ích ổn định.
- Môi trường riêng `.runtime/phase03c-dl`, torch 2.9.1+cpu. Test 34/34, hồi quy trước thay đổi 23/23. LSTM/STGCN lặp seed 381 khớp. Skill discovery 14/14, 0 lỗi.
- Trước Phase 03D chờ phê duyệt riêng, bàn với GVHD về địa bàn, nguồn, sensor, ràng buộc tín hiệu và paired seeds. Thiết kế controller ở báo cáo Phase 03D. VNeID thật, dữ liệu định danh, điều khiển thực, S1–S3, 120 run chính, Dashboard, Citizen App và Unity ở ngoài phạm vi thực nghiệm này.

[Phase 03C](reports/phase03c/PHASE_03C_COMPLETION_REPORT.md) · [Chỉ mục](reports/phase03c/EVIDENCE_INDEX.md) · [Lịch sử Phase 03AB](reports/phase03ab/PHASE_03AB_COMPLETION_REPORT.md)
