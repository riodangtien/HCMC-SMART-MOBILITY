# Audit hạ tầng tín hiệu SUMO

Audit toàn bộ Văn Thánh PROVISIONAL từ bundle v2, SHA-256 mạng `76ec65afc81fc219875c07853e5c5fbd0e2a330b76f24088c1f25fb2f5392dd5`. Kiểm được 1.016 nút, 1.942 cạnh đường có hướng (không đếm cạnh nội bộ), 52 controller, 77 E2 và bảy node khảo sát J1–J7.

| Thành phần đã khóa | Nút pilot `2146838337` |
|---|---|
| Program native | `0`, static, offset 0 s |
| Hai hướng vào | `525277407` (2 làn), `1508462064` (1 làn), cả ba làn có E2 |
| Hướng ra | `1416277570`, `1508462063` |
| Pha và thứ tự | `GGGrr` 39 s → `yyyrr` 6 s → `rrrGG` 39 s → `rrryy` 6 s → quay vòng |
| Xung đột | (0,3), (1,3), (1,4), (2,3), (2,4), từ request-index và foe matrix của SUMO |
| Queue và capacity | E2 jam và lane halting trong simulator. Dung lượng lane hữu hiệu proxy floor(length/7,5 m), tối thiểu 1 |
| Người đi bộ | Không có controlled crossing được mô hình hóa trong pilot. Cấp phép class trên lane không đồng nghĩa có crossing kiểm soát bằng đèn. |

Một site qua tiêu chí hai pha protected distinct, native clearance, conflict index, scope đơn nút, single static zero offset và E2 đủ các làn vào. 51 site còn lại giữ mặc định. Đa số chỉ có một nhóm xanh trong network xuất tự động. Bảy vị trí J1–J7 theo OSM không khớp trực tiếp controller ID trong topology này, nên pilot không đại diện cho J1–J7. Danh mục đầy đủ từng site, program, links, lane, detector, conflict và lý do loại nằm trong `signal-network-audit.json`.

Phân loại nguồn. Mạng/quan hệ xung đột suy ra từ mô hình OSM/SUMO. Detector, demand, thời lượng xanh và quy tắc storage là tổng hợp hoặc suy diễn mô phỏng. Không có pha, detector, nhu cầu, năng lực hay xung đột được xác minh hiện trường. [SUMO traffic lights](https://sumo.dlr.de/docs/Simulation/Traffic_Lights.html) · [Lane area detectors](https://sumo.dlr.de/docs/Simulation/Output/Lanearea_Detectors_%28E2%29.html)
