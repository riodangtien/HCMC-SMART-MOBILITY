# Kiến trúc hệ thống

```mermaid
flowchart LR
  GIS["Nguồn dữ liệu và GIS"] --> DEM["Nhu cầu và cấu hình"]
  DEM --> SUMO["SUMO và TraCI"]
  SUMO --> RUN["Manifest, snapshot, KPI"]
  RUN --> AI["Dự báo và điều phối mô phỏng"]
  AI -. "kịch bản đã kiểm soát" .-> SUMO
  RUN --> API["API và WebSocket"]
  API --> WEB["Dashboard / Citizen"]
  API --> TWIN["Unity replay"]
  MOCK["Định danh và consent giả lập"] --> API
```

Phase 01 hiện thực fixture, runner và lưu file. Các khối API, AI, Unity, dashboard và công dân là kiến trúc đề xuất theo KB `4 và LR `2. SUMO giữ thẩm quyền tiến thời gian, công bố snapshot và nhận quyết định qua worker. Các client dùng `run_id`, `sequence` và `sim_time_s`. Khi reconnect, đọc snapshot mới nhất trước cập nhật tiếp.

Dùng CSV/JSON/Parquet và thư mục run bất biến ở mốc đầu. Bổ sung DB khi có nhiều truy vấn lặp hoặc thao tác đồng thời. Backend đề xuất FastAPI/Pydantic/Uvicorn. Frontend đề xuất React/TypeScript/Vite/MapLibre, dùng Playwright cho E2E và Vitest cho logic khi đến mốc. [FastAPI](https://fastapi.tiangolo.com/). [React](https://react.dev/learn). [Vite](https://vite.dev/guide/). [MapLibre](https://maplibre.org/maplibre-gl-js/docs/).
