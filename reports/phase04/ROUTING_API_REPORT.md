# Routing API

`POST /v1/routing` dùng RouteEngine 03E.1 với mạng Văn Thánh V2 và route guards. Input edge IDs, class, thời điểm đi, preference, graph hash, optional recorded run context. R1 trả free-flow proxy. R2 đọc phút đã ghi theo sim_time. R3 dùng forecast cùng run/graph/version và horizon hỗ trợ, khi thiếu điều kiện có fallback hoặc báo unavailable. Tất cả dữ liệu tham chiếu của run context được kiểm checksum.

Response gồm path, distance m, cost sources, ETA điểm qua quality guard, ETA interval null, lựa chọn và reason. Route greenest là proxy theo distance. Reliable giữ BLOCKED do chưa có uncertainty. Không nhận địa chỉ, lịch sử vị trí hay tính điều hướng thật. [ETA guard](ETA_QUALITY_GUARD_REPORT.md)
