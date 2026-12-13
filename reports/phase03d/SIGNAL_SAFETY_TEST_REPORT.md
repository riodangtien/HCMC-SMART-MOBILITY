# Kiểm tra an toàn trên đèn thực sự do SUMO ghi lại

Fixture chạy 150 bước mỗi policy fixed, actuated, pressure với chuỗi hai xanh, vàng và toàn đỏ. Các run kiểm được `GGrr`, `yyrr`, `rrrr`, `rrGG` và `rryy`. Trace actual lấy `getProgram`, `getPhase`, `getRedYellowGreenState`, spent và remaining. Safety monitor kiểm mỗi giây hai pha liền nhau, duration xanh trong bounds, vàng/toàn đỏ giữ nguyên, không có protected conflicting green.

Pilot 25 run có 4.286 thay pha, 17.711 quyết định, 134 đề xuất bị từ chối, 0 vi phạm Safety Gate monitor. Max red-service gap 53 s, trần cấu hình 60 s. 0 xe liên quan va chạm, 2 lượt teleport thuộc S0 dense. Lượt lặp được lưu riêng. Các test còn gồm 30 chu kỳ greens sinh từ seed 7100, phase jump sai, min/max, spillback, actual fallback stale và actual socket loss. [Ràng buộc](SAFETY_GATE_REPORT.md)
