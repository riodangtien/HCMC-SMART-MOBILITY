# Kiến trúc CMS ngoại tuyến

```mermaid
flowchart LR
    F[Trip fixture và claims] --> V[Kiểm scope và time]
    P[Registry version] --> E[CMS và policy variants]
    V --> E
    S[TripSession và consent] --> E
    E --> C[Citizen contract current trip]
    E --> A[Aggregate fixture Dashboard]
    H[03E.2 manifests đã verify] --> D[Person-delay baseline]
    D --> A
    R[Mock appeal] --> S
```

`domain.py` kiểm model/claim. `policy.py` dùng Decimal và registry bất biến ở cấp policy. `engine.py` tính thuần theo input/time/policy, trả audit trace. `lifecycle.py` sở hữu dữ liệu của một chuyến và đồng hồ monotonic, thay đổi hoặc xóa trong bộ nhớ. `person_delay.py` là pipeline độc lập, chỉ dùng stream SUMO lịch sử qua adapter. `contracts.py` xuất current view hoặc aggregate. CLI phân biệt fresh run, verify/checksum của kết quả đã ghi và rebuild mới. Không có database, backend nhận hồ sơ hoặc liên kết bộ điều khiển.

Các nhánh thiếu/không tin cậy trả trạng thái và quyền đi cơ bản. Không persist response của session. Datasets nghiên cứu chỉ chứa synthetic fixtures được tạo có seed, hoặc thống kê từ simulators đã nghiệm thu.
