# Cấu trúc workspace

**HCMC Smart Mobility · Phase 01 · 13/12/2026 (Asia/Bangkok)**

Repo Git riêng ở `C:/Users/Admin/Documents/Codex/HCMC-SMART-MOBILITY`. Thư mục gốc có thuộc tính directory thông thường, đường dẫn nằm ngoài OneDrive và đích chưa tồn tại lúc tạo. `git init --initial-branch=main` thành công.

| Vị trí | Vai trò |
|---|---|
| `AGENTS.md`, `README.md`, `CHANGELOG.md`, `.gitignore`, `.env.example` | Chỉ dẫn, khởi động, thay đổi, loại tệp khỏi Git và biến giả lập |
| `.agents/skills/`, `.codex/` | Skills repo và cấu hình MCP cấp repo hiện để trống |
| `apps/dashboard/`, `apps/citizen-app/` | Chỗ dành cho client tương lai |
| `services/api/`, `services/ai-engine/`, `services/simulation/` | Chỗ dành cho cutover sang service |
| `digital-twin/unity/`, `packages/shared/`, `database/` | Unity tương lai, hợp đồng chia sẻ, thiết kế lưu trữ |
| `datasets/raw/`, `processed/`, `synthetic/`, `metadata/` | Phân khu dữ liệu. Raw và processed bị ignore, fixture nhỏ có thể review. |
| `simulation/networks/`, `routes/`, `scenarios/`, `configs/` | Định nghĩa mạng, tuyến, registry và config SUMO |
| `experiments/`, `research/`, `docs/` | Schema, hồ sơ nghiên cứu và 20 tài liệu tri thức |
| `scripts/`, `tests/`, `configs/` | Điều phối setup, smoke, kiểm thử và chỗ dành cho cấu hình thêm |
| `reports/`, `outputs/` | Báo cáo theo dõi commit và bằng chứng cục bộ bị Git ignore |
| `.runtime/`, `.venv/`, `.uv-cache/` | Python riêng, venv và uv cache, bị Git ignore |

Cấu trúc giữ nguyên các khu vực yêu cầu. Bổ sung `pyproject.toml`, `uv.lock`, `.python-version`, `.gitattributes` và runtime/cache được ignore. Các thư mục chưa triển khai có `.gitkeep`; fixture nằm ở `simulation/` thay vì service để tránh hai nguồn cấu hình.
