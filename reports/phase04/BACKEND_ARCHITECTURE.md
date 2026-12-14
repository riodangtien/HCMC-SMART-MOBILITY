# Kiến trúc backend Phase 04

```mermaid
flowchart LR
  B[Console và clients local] --> A[FastAPI DTO và guards]
  A --> D[(SQLite metadata)]
  A --> Q[Supervisor]
  Q --> W[Worker subprocess duy nhất]
  W --> O[Scenario Orchestrator 03G]
  O --> S[SUMO / TraCI]
  S --> P[Read-only observer sau bước xác nhận]
  P --> J[JSONL live journal]
  O --> E[Manifest và native scientific artifacts]
  J --> A
  E --> A
  A --> B
```

HTTP chỉ xác thực, xếp hàng và đọc projection. SQLite ghi trạng thái bền nhưng vẫn để stream sự kiện trên đĩa. Job diễn ra trong Python subprocess, dùng clock sẵn có của simulation.engine hoặc dpla.adapter. Hai OS lease khóa máy chủ theo data directory và worker theo đúng instance. Connection WebSocket đọc JSONL theo cursor, request/client không gọi simulationStep.

`services/backend/dto.py` định nghĩa input, `app.py` HTTP/lifecycle, `domain.py` dùng module nghiên cứu gốc, `evidence.py` kiểm manifest và xuất dữ liệu, `worker.py` điểm vào subprocess, `security.py` layer request. File `database/phase04-v1.sql` là migration ban đầu. Hạ tầng dùng loopback với network/artifact đã xác minh và dữ liệu giả lập chỗ định danh.
