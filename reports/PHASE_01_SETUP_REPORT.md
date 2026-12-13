# Nghiệm thu setup Phase 01

**HCMC Smart Mobility · 13/12/2026 (Asia/Bangkok)**

**Kết luận:** Hoàn thành nền tảng Phase 01 và dừng chờ nghiệm thu. Workspace `C:/Users/Admin/Documents/Codex/HCMC-SMART-MOBILITY` nằm ngoài OneDrive, có Git local nhánh `main` và không có remote. Môi trường Python 3.12.15 x64, SUMO 1.29.0/TraCI, dữ liệu giả lập và GIS đã được kiểm thử.

| Nhóm yêu cầu | Kết quả |
|---|---|
| Tài liệu và nghiên cứu | 20 tài liệu tri thức. Ghi khác biệt giữa đề cương, hồ sơ tri thức và roadmap. Bộ số liệu trong nguồn gián tiếp chỉ được nhắc như tham chiếu. |
| Repo và hướng dẫn | `AGENTS.md`, cấu trúc yêu cầu, config cấp repo, lockfile và nhật ký tiến độ. Git không theo dõi môi trường cài đặt, dữ liệu thô hoặc đầu ra. |
| Phụ thuộc | 28 gói trong môi trường Windows x64, khóa bằng uv. Tái dùng Git và uv sẵn có. |
| Kiểm thử | 5/5 pytest pass, Ruff check/format pass. Hai run normalized fixture trùng KPI, đủ 8/8 xe và 64 bước. |
| Skills | 11/11 skill ưu tiên được Codex nhận diện, 9 skill theo mốc hoãn. |
| MCP | Rà soát 8 nhóm tích hợp, dùng tài liệu và CLI/SDK cho P0/P1. Thêm 0 server và không thay đổi cấu hình người dùng. |
| Môi trường nâng cao | Frontend/backend, DB server, GPU training và Unity được hoãn theo mốc. Có tài liệu quyết định, quan sát phần cứng và kế hoạch tiếp theo. |

Checklist theo mục XI của yêu cầu Phase 01 có **14 PASS, 0 FAIL còn mở và 1 N/A**, tương đương **100% trong 14 tiêu chí áp dụng**. N/A là thử kết nối MCP mới vì không cài thêm. Discovery skill kiểm chứng 11 skill đã soạn ở mốc này, không bao gồm 9 skill hoãn. Smoke GUI chỉ xác nhận binary và lời gọi version. Xem [chi tiết nghiệm thu](SMOKE_TEST_REPORT.md).

Lỗi DNS và loopback trong sandbox mặc định đã được xử lý qua phê duyệt từng lệnh. Các đợt đo chỉ dùng fixture hư cấu. Không thu dữ liệu thật, phát triển tính năng sản phẩm, chạy 120 lượt chính hay kích hoạt Phase 02. Các chênh lệch về cỡ mẫu, SUS và quy mô kỹ thuật chờ GVHD xác nhận ở `docs/RESEARCH_SCOPE_DECISIONS.md`.

## Gói bàn giao

- [Cấu trúc](PROJECT_STRUCTURE.md), [phụ thuộc](INSTALLED_DEPENDENCIES.md), [môi trường](../ENVIRONMENT_LOCK.md).
- [MCP](MCP_SETUP_REPORT.md), [Skills](SKILLS_SETUP_REPORT.md), [smoke test](SMOKE_TEST_REPORT.md), [phần cứng](HARDWARE_BENCHMARK.md).
- [Điều kiện còn lại](REMAINING_BLOCKERS.md), [kế hoạch Phase 02](PHASE_02_DEVELOPMENT_PLAN.md), [bàn giao AI](../AI_HANDOFF.md).
