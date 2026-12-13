# Thành phần đã cài và tái sử dụng

**Phạm vi** chỉ môi trường riêng của repo. Kiểm chứng bằng `importlib.metadata.distributions()`, `sys.base_prefix` và `uv sync --locked --group simulation`.

| Nhóm | Phiên bản đã cài / xác minh |
|---|---|
| Runtime | CPython 3.12.15 x64 qua uv |
| Khoa học | NumPy 2.5.5, Pandas 3.1.2, SciPy 1.18.1, scikit-learn 1.10.0 |
| Kiểm thử | pytest 9.2.0, Ruff 0.17.7 |
| Mô phỏng | eclipse-sumo 1.29.0, sumo-data 1.29.0, TraCI 1.29.0, sumolib 1.29.0 |
| GIS / I/O | GeoPandas 1.2.1, pyogrio 0.13.0, pyproj 3.8.0, Shapely 2.2.0, PyArrow 26.0.1 |
| Quan trắc tài nguyên | psutil 7.2.2 |
| Khác theo lock | Pygments 2.21.0, certifi 2026.11.20, cloudpickle 3.1.3, colorama 0.4.6, iniconfig 2.3.1, joblib 1.6.0, narwhals 2.31.0, packaging 26.4, pluggy 1.7.0, python-dateutil 4.0.0, threadpoolctl 3.8.0, tzdata 2026.6 |

SUMO và netconvert đã dùng để chạy headless và dựng mạng. `sumo-gui.exe` có trong gói Windows, lệnh `sumo-gui --version` mã thoát 0 và phiên bản xác nhận qua metadata phân phối `1.29.0`. Chưa quan sát launch GUI tương tác. [Wheel SUMO chính thức](https://pypi.org/project/eclipse-sumo/1.29.0/). [Hướng dẫn Eclipse SUMO](https://eclipse.dev/sumo/docs/Downloads.html).

**Tái sử dụng** Git 2.50.1.windows.1 và uv 0.13.1 trong setup. Node.js 22.16.0, npm 10.9.2, pnpm 10.26.1 theo audit sẵn cho giai đoạn web, chưa dùng để cài frontend.

**Chưa cài trong Phase 01** OSMnx, QGIS Desktop, FastAPI/Uvicorn/Pydantic, React/TypeScript/Vite/MapLibre, Playwright/Vitest, PostgreSQL/PostGIS, Docker, WSL2, PyTorch, CUDA Toolkit, Unity package và MCP mới. GIS dùng wheel pyogrio/pyproj hiện tại, không cài GDAL toàn hệ thống. Các hạng mục theo mốc được nêu trong `PHASE_02_DEVELOPMENT_PLAN.md`.
