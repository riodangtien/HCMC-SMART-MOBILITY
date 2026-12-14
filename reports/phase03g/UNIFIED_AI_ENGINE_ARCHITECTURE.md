# Kiến trúc AI Engine

```mermaid
flowchart LR
    CLI --> O[Scenario Orchestrator]
    O --> N[Network Registry và model gate]
    N --> S[SUMO State Provider]
    S --> F[Closed-minute Feature Pipeline]
    F --> P[Forecast Service]
    F --> C[Classification Service]
    P --> R[Routing Service]
    N --> D[Departure Optimizer và reference]
    N --> M[CMS theo chuyến]
    S --> T[Signal Control]
    S --> L[DPLA Research Service]
    M --> L
    R --> G[Safety Gate]
    T --> G
    L --> G
    G --> S
    S --> E[Event Store]
    C --> E
    E --> K[KPI Aggregator và kiểm tra fairness ngoại tuyến]
    E --> U[Replay và Product Data Adapter]
    A[Clustering ngoại tuyến] --> U
```

| Trách nhiệm | Chủ sở hữu và điểm nối |
|---|---|
| Validate và lifecycle | `unified.orchestrator` chặn mode, hồ sơ nhu cầu, hash mạng, metadata dataset và registry; bao bọc runner lịch sử bằng checkpoint tùy chọn. |
| Step và quan sát | `simulation.engine.drive` hoặc `dpla.adapter.simulate`, mỗi run dùng một nơi. Đồng hồ logic t là giây SUMO đã xác nhận. |
| Feature và forecast | LiveRouter tạo cửa sổ phút đã đóng, ForecastAdapter của 03E.1 áp TTL và version. Forecaster CPU dùng joblib cục bộ do 03C tạo. |
| Phân loại và phân cụm | Live publisher phát nhãn quy tắc từ phút đã ghi, bộ phân loại tương lai chưa phục vụ. Cluster được đọc qua registry và báo cáo độc lập. |
| Quyết định | Pressure trên đúng site, route theo graph/route guards, departure lên lịch trước bước chạy, CMS và DPLA trong fixture với gate nguyên gốc. |
| Kết quả | Files native phục vụ tái lập. Envelope v1 loại bỏ trường ngoài allowlist. KPI offline và replay xác minh hash trước đọc. |

Đường dẫn sản phẩm đọc trạng thái đã xuất. Forecast độ phủ thấp, cluster ngoại tuyến và ETA chưa hiệu chuẩn giữ trạng thái riêng. Reference DPLA đọc nhu cầu tổng hợp đã công bố trước t và chạy trên mạng fixture.
