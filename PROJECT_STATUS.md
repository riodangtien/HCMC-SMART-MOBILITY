# Trạng thái HCMC Smart Mobility

**Phase 04 bàn giao backend hoạt động trên Windows, localhost.** FastAPI, SQLite, một SUMO worker, domain streaming và mock session sẵn cho thử nghiệm local. Phase 05A đã bàn giao Preview cục bộ, chờ nghiệm thu. ETA interval, H30/H60, D4, DPLA Văn Thánh và định danh thật còn chặn.

| Khu vực | Trạng thái | Bằng chứng |
|---|---|---|
| Phase 02 S0 và Phase 03AB | Đã hoàn thành kỹ thuật | GIS/S0, baseline CPU và bộ dữ liệu lịch sử |
| Phase 03C | Đã nghiệm thu kỹ thuật | Dataset V2, registry HistGB H5/H15 |
| Phase 03D | Đã nghiệm thu kỹ thuật giới hạn | 25 pilot + repeat, actual signal safety tại một site và fixture. Chưa nghiệm thu hiệu quả, forecast uplift hoặc multi-site. |
| Phase 03D.5 | Hoàn thành audit | Hai Word gốc đã đọc, 111 RTM, 18 quyết định, 53/53 regression |
| Phase 03E.0 | Fixture PASS, Văn Thánh đa nút BLOCKED | 60 paired pilot, giữ kết quả bất lợi, 67/67 tests, 1/52 site Văn Thánh |
| Track A và nguồn quan sát | Có công cụ chuẩn bị, chờ duyệt | Phiếu 25 câu, consent, codebook và protocol A/B chưa triển khai |
| Phase 03E.1 | Routing-only đã kiểm tra trên SUMO | S2-ROUTING-PILOT, 40 lượt độc lập, 78/78 tests |
| Phase 03E.2 | Routing + departure pilot | 16 lượt chính, hai cặp S1 một nút, 87/87 tests |
| Phase 03E.3 | Hoàn tất kỹ thuật trong mô phỏng | A cấp chuyến, B proxy, C theo hướng; 101 tests và 4/4 fits tái lập |
| Phase 03F.1 | Mô phỏng CMS theo chuyến, person-delay và quay vòng consent | 139 tests, 480 ca, 6 run lịch sử, 14/14 tệp tái lập |
| Phase 03F.2 | S3/DPLA fixture tổng hợp | 163 tests, 15 lượt ghép cặp, 28 lượt độ nhạy/lỗi và 2 lần tái chạy |
| S2 đầy đủ, S3 và full-stack | Chờ các điều kiện mở | D4 và S2 toàn hành lang BLOCKED |

[03D.5](reports/phase03d5/PHASE_03D5_COMPLETION_REPORT.md) · [Roadmap](reports/phase03d5/REVISED_MASTER_ROADMAP.md) · [Lịch sử 03D](reports/phase03d/PHASE_03D_COMPLETION_REPORT.md)

[Nghiệm thu 03E.0](reports/phase03e0/PHASE_03E0_COMPLETION_REPORT.md) · [Kế hoạch 03E.1](reports/phase03e0/PHASE_03E1_DEVELOPMENT_PLAN.md)

[Bàn giao 03E.1](reports/phase03e1/PHASE_03E1_COMPLETION_REPORT.md)

[Nghiệm thu 03E.2](reports/phase03e2/PHASE_03E2_COMPLETION_REPORT.md) · [Kế hoạch 03E.3](reports/phase03e2/PHASE_03E3_DEVELOPMENT_PLAN.md)

[Nghiệm thu 03E.3](reports/phase03e3/PHASE_03E3_COMPLETION_REPORT.md) · [Đề xuất 03F](reports/phase03e3/PHASE_03F_DEVELOPMENT_PLAN.md)

[Bàn giao 03F.1](reports/phase03f1/PHASE_03F1_COMPLETION_REPORT.md) · [Kế hoạch 03F.2](reports/phase03f1/PHASE_03F2_DEVELOPMENT_PLAN.md)

[Bàn giao 03F.2](reports/phase03f2/PHASE_03F2_COMPLETION_REPORT.md) · [Kế hoạch 03G](reports/phase03f2/PHASE_03G_DEVELOPMENT_PLAN.md)

## Phase 03G

12 lượt routing holdout, 17 ca pilot đúng expected, 192 kiểm thử PASS. Trạng thái M03G.1–19 và nguồn chứng minh trong [gói báo cáo](reports/phase03g/PHASE_03G_COMPLETION_REPORT.md). Phase 04 [chờ phê duyệt](reports/phase03g/PHASE_04_DEVELOPMENT_PLAN.md).

## Phase 04

226 kiểm thử và pilot HTTP/WebSocket thật. S0, S1, S2 pilot V2 và S3/S3-off fixture đã chạy qua worker. Có cancel, restart recovery, replay và export. [Nghiệm thu](reports/phase04/PHASE_04_COMPLETION_REPORT.md) · [Kế hoạch 05A](reports/phase04/PHASE_05A_DEVELOPMENT_PLAN.md)

## Nghiệm thu runtime Phase 04

Đã kiểm lại trên Windows qua launcher, Chrome, HTTP/WebSocket và SUMO. 229 kiểm thử đạt. Đã sửa worker orphan và liên kết PID/cổng launcher. Giới hạn nghiên cứu Phase 04 giữ nguyên. [Nghiệm thu](reports/phase04/PHASE_04_FINAL_ACCEPTANCE_REPORT.md)

## Phase 05A · nền thiết kế

PARTIALLY IMPLEMENTED. 19 tài liệu, bộ token, 96 SVG, 46 mẫu và catalogue 15 màn hình đã bàn giao. Preview chạy offline. Figma trực tiếp bị chặn, 15 icon đề xuất chờ duyệt. [Nghiệm thu](docs/phase05a/PHASE_05A_COMPLETION_REPORT.md) · [Preview](apps/design-system/index.html)

## Phase 05B–07 · sản phẩm chạy thật cục bộ

Dashboard D1–D5, Citizen App và Digital Twin 3D (web, three.js) dùng API Phase 04 thật khi mở qua backend; trang `/ui/` có chế độ trình bày chạy cặp SUMO. Phản ánh sự cố là MOCK. Các mục H30/H60, ETA interval, DPLA Văn Thánh, D4 và VNeID vẫn chặn. Kế hoạch batch Phase 06 (`simulation/configs/phase06-confirmatory.json`) ở trạng thái DRAFT, chờ giá trị GVHD. [Báo cáo hoàn thiện](reports/phase05c-07/SYSTEM_COMPLETION_REPORT.md) · [05B](docs/phase05b/PHASE_05B_PROTOTYPE_REPORT.md)
