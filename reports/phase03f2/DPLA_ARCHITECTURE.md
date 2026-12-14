# Kiến trúc DPLA ngoại tuyến

```mermaid
flowchart LR
  D[Original synthetic demand] --> P[RouteGraph và Departure Optimizer]
  P --> C[CMS thuần theo chuyến]
  P --> S[SUMO]
  C --> O[Quan sát person-flow]
  S --> O
  O --> T[Trigger]
  T --> F[FSM]
  S --> G[Safety Gate]
  F --> G
  G --> A[Owner TraCI đổi quyền và đọc lại]
  A --> S
  S --> R[Trace và KPI]
  R --> U[Dashboard Citizen Unity contracts]
```

Một owner gọi simulationStep. Hai signal controller dùng rule pressure và Safety Gate kế thừa, chỉ thay duration các pha phù hợp. Routing và departure tính trước chuyến qua graph đã khóa; không ghi signal. Observer đo detector và kích hoạt topic theo clock. FSM đề xuất, gate độc lập đánh giá, adapter thực thi trên lane cố định, luôn đọc lại. Evidence export chạy từ trace đã ghi, không sinh thêm quyết định điều khiển.
