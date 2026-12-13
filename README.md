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

## Phase 02 · S0 Văn Thánh

Phạm vi PROVISIONAL. Nhu cầu và đội xe là giả định tổng hợp, kết quả thuộc lớp mô phỏng. Dữ liệu OSM gốc có SHA-256 trong datasets/metadata/van-thanh-study.json; có thể đặt lại tệp từ gói bàn giao trong datasets/raw/van-thanh.osm.xml.

Chạy tại thư mục gốc của repo, dùng tên bundle và run ID mới. Nhóm plotting chỉ cần khi tạo biểu đồ.

```powershell
  uv sync --locked --group simulation --group plotting
  ./.venv/Scripts/python.exe -m scripts.prepare_network --target datasets/processed/van-thanh-rebuild-new
  ./.venv/Scripts/python.exe -m scripts.validate_network --bundle datasets/processed/van-thanh-rebuild-new --raw datasets/raw/van-thanh.osm.xml
  ./.venv/Scripts/python.exe -m services.simulation.engine --bundle datasets/processed/van-thanh-rebuild-new --run-id s0-new --profile morning --trips 100 --seed 42
```

Trong phiên Codex, socket TraCI loopback có thể cần phê duyệt lệnh. Không cần mạng sau khi có bundle và môi trường đã khóa. Xem [ranh giới](research/STUDY_BOUNDARY.md), [phương pháp KPI](research/S0_KPI_METHOD.md) và [báo cáo Phase 02](reports/phase02/PHASE_02_COMPLETION_REPORT.md).

## Phase 03A–03B · dự báo tốc độ

Đọc [bàn giao Phase 03AB](reports/phase03ab/PHASE_03AB_COMPLETION_REPORT.md) trước khi dùng dataset. Bằng chứng mô phỏng giữ ngoài Git. Dùng dataset và mô hình theo checksum của gói bàn giao, chạy trong venv đã khóa. Đầu vào CLI inference cần cạnh tại khoảng đủ 60 s và cả dataset hash/model version khớp; tập test và profile không thay đổi khi đánh giá.

Các module: scripts.generate_traffic_batch, services.ai_engine.dataset, services.ai_engine.forecasting (train/forecast) và scripts.plot_forecasting. Lệnh có help và các giai đoạn được báo cáo riêng.
