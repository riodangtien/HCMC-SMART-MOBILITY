# HCMC Smart Mobility

Nền tảng nghiên cứu cho nguyên mẫu giao thông thông minh, AI và Digital Twin. Phase 01 thiết lập môi trường riêng và mạng giả lập kiểm tra. Đề cương giữ danh mục sản phẩm nghiên cứu theo phê duyệt của GVHD. [Quyết định phạm vi](docs/RESEARCH_SCOPE_DECISIONS.md).

## Chạy từ PowerShell tại gốc repo

```powershell
./scripts/setup.ps1
uv run --locked --group simulation ruff check .
uv run --locked --group simulation ruff format --check .
uv run --locked --group simulation python -m pytest -q
uv run --locked --group simulation python -m scripts.run_smoke --run-id demo-smoke
```

Script setup cài Python và phụ thuộc vào thư mục dự án. Cần mạng HTTPS đến nguồn Astral và PyPI cho lần cài mới. Kiểm tra [ENVIRONMENT_LOCK.md](ENVIRONMENT_LOCK.md) và [TEST_REPORT.md](TEST_REPORT.md) để biết trạng thái lockfile, kiểm thử và lệnh thực tế trên máy này. Để đối chiếu, lặp lệnh với run ID khác và cùng seed, rồi chạy python -m scripts.compare_runs với hai đường dẫn manifest. Mỗi lần chạy cần chọn `run-id` mới. Tệp dữ liệu sinh ra trong `outputs/`.

## Tài liệu

- [Điểm vào](docs/PROJECT_OVERVIEW.md), [kiến trúc](docs/SYSTEM_ARCHITECTURE.md) và [lộ trình](docs/MASTER_ROADMAP.md).
- [Giao thức thí nghiệm](docs/EXPERIMENT_PROTOCOL.md), [KPI](docs/KPI_DEFINITIONS.md) và [nguồn tham chiếu](docs/REFERENCES.md).
- [Trạng thái](PROJECT_STATUS.md), [backlog](TASK_BACKLOG.md) và [bàn giao](AI_HANDOFF.md).
