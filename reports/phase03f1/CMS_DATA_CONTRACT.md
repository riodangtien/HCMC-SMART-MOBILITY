# Hợp đồng dữ liệu Phase 03F.1

Schema `simulation/scenarios/cms-research-contract-v1.json` v1 có Trip, Claim, Citizen và Dashboard. Trip/Claim chỉ nhận enum đã khai báo và không chứa dữ liệu định danh thật. Runtime kiểm scope, validity clock, claim/type consistency, occupancy và registry. Decimal score dùng chuỗi để không mất precision. `current_trip` null khi khách hoặc đã purge. Giữ read/appeal/withdraw flags và `NO_STORE`; responses không được lưu ở các bản sao client khi phát triển sau.

Dashboard xuất counts P1–P4, P0 độc lập, score coverage, missing/conflict, occupancy basis, nhóm fairness và KPI person-delay. `historical_baseline` ghi rõ network, seed, arm và thông số occupancy. Score fixture và delay lịch sử giữ hai provenance riêng. JSON examples được kiểm bằng Test-Json trên schema Draft 2020-12 cùng 480 trips và 2.794 claims. Không có bảng xếp hạng hay key thực thi.
