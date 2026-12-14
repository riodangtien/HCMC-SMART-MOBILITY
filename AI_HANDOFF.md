# Bàn giao AI · HCMC Smart Mobility

Mốc hiện hành là Phase 05A, chờ nghiệm thu. Mở [Preview offline](apps/design-system/index.html), đọc [bàn giao](docs/phase05a/PHASE_05A_COMPLETION_REPORT.md), [QA](docs/phase05a/PHASE_05A_QA_REPORT.md) và [kế hoạch Phase 05B chờ duyệt](docs/phase05a/PHASE_05B_DEVELOPMENT_PLAN.md). Backend hiện hành theo [nghiệm thu Phase 04](reports/phase04/PHASE_04_COMPLETION_REPORT.md).

## Lịch sử Phase 03F.2

Repo C:/Users/Admin/Documents/Codex/HCMC-SMART-MOBILITY, main. Intake 784fc4de2239661a4c2b15f4d6ec0ae6eba4f709; core deb1595a955c4e00c6adcc94eab13ebff887a33c; release contract 9fd1d72e6f68758454775c060e4a41e4fe181095. Xem preservation.json cho commit bàn giao.

- [Nghiệm thu](reports/phase03f2/PHASE_03F2_COMPLETION_REPORT.md), [RTM](reports/phase03d5/RESEARCH_REQUIREMENTS_TRACEABILITY.csv), [kế hoạch 03G](reports/phase03f2/PHASE_03G_DEVELOPMENT_PLAN.md).
- services/dpla, scripts/run_phase03f2.py và phase03f2-preregister.json. Mạng dpla-lab-v1, 2 signal controllers, lane eastbound và chốt hai quy tắc off. SUMO actual/readback là nguồn trạng thái.
- 139 preflight, 163 final, 15 primary +16 sensitivity +12 faults. 2/3 S3 activate/restore. Một seed delta người-giây +4.036, seed khác −1.910; cả hai ca làm tăng người-giây nhóm non-priority. Giữ bốn fault fail-stop và 2 replay.
- DPLA Văn Thánh, ROU-06/10 và H5 BLOCKED. Forecast V/C là lịch tổng hợp, không dùng speed làm capacity. UI/backend/Unity và Phase 03G chưa triển khai.

## Phase 03G

Core commit `eee6f689a1c8eb335a7f615789373978e5e1ab0b`, registry update `8ce8b3a0dfbac2d8f3cde2db0d047e25a0e807d6`, protocol `4a9f989ac9afe0c07c8a0f0cde1e12392598a9b0`. Entry point `python -m scripts.run_phase03g`; sim state do một owner quản lý. 192 pytest PASS, 17/17 pilot expected, 12 H15 arm-runs và 14 model entries. Source/candidate/metrics có hash riêng. Lượt hủy, lỗi và blocked giữ manifest. Xem [bàn giao](reports/phase03g/PHASE_03G_COMPLETION_REPORT.md). Chờ duyệt Phase 04; giữ local-first, mock-only, research-only; không push hoặc đổi cấu hình ngoài repo.

## Phase 04

Core `81935caf73f7659dcccc237f6b4c1f640cc28674`, bản qualification `b34761380e03d0277209227b95ea451762e59229`. Khởi động `START_BACKEND.bat`, chọn run qua local console hoặc Swagger, dừng bằng `STOP_BACKEND.bat`. Gói Phase 04 có HTTP/WS thực, recovery, parity và 226 bài kiểm thử. Nguồn khoa học và bộ lock versioned có checksum. Phase 05A chờ duyệt, tiếp tục giữ local-first và mock-only. [Bàn giao](reports/phase04/PHASE_04_COMPLETION_REPORT.md) · [Launcher](reports/phase04/LOCAL_LAUNCHER_GUIDE.md)

## Nghiệm thu runtime Phase 04

Đã kiểm lại trên Windows qua launcher, Chrome, HTTP/WebSocket và SUMO. 229 kiểm thử đạt. Đã sửa worker orphan và liên kết PID/cổng launcher. Phase 05A chờ duyệt, các giới hạn nghiên cứu giữ nguyên. [Nghiệm thu](reports/phase04/PHASE_04_FINAL_ACCEPTANCE_REPORT.md)
