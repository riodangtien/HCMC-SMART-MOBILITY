# Bàn giao AI · Phase 03F.2

Repo C:/Users/Admin/Documents/Codex/HCMC-SMART-MOBILITY, main. Intake 784fc4de2239661a4c2b15f4d6ec0ae6eba4f709; core deb1595a955c4e00c6adcc94eab13ebff887a33c; release contract 9fd1d72e6f68758454775c060e4a41e4fe181095. Xem preservation.json cho commit bàn giao.

- [Nghiệm thu](reports/phase03f2/PHASE_03F2_COMPLETION_REPORT.md), [RTM](reports/phase03d5/RESEARCH_REQUIREMENTS_TRACEABILITY.csv), [kế hoạch 03G](reports/phase03f2/PHASE_03G_DEVELOPMENT_PLAN.md).
- services/dpla, scripts/run_phase03f2.py và phase03f2-preregister.json. Mạng dpla-lab-v1, 2 signal controllers, lane eastbound và chốt hai quy tắc off. SUMO actual/readback là nguồn trạng thái.
- 139 preflight, 163 final, 15 primary +16 sensitivity +12 faults. 2/3 S3 activate/restore. Một seed delta người-giây +4.036, seed khác −1.910; cả hai ca làm tăng người-giây nhóm non-priority. Giữ bốn fault fail-stop và 2 replay.
- DPLA Văn Thánh, ROU-06/10 và H5 BLOCKED. Forecast V/C là lịch tổng hợp, không dùng speed làm capacity. UI/backend/Unity và Phase 03G chưa triển khai.
