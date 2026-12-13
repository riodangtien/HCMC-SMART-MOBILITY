# Lộ trình kỹ thuật và mốc nghiên cứu

| Mốc | Đầu ra | Điều kiện qua mốc |
|---|---|---|
| Phase 01 | Repo, docs, skills, runtime và fixture | Nghiệm thu mọi hạng mục Phase 01 theo minh chứng |
| Phase 02 | Hành lang xác nhận, GIS hợp lệ và S0 kỹ thuật | Nguồn có quyền, mạng được kiểm tra, run tái lập, đọc KPI |
| Sau S0 | Baseline dự báo CPU và S1 | Tách dự báo/điều khiển, đối chiếu rule-only |
| Sau S1 | S2/S3, mock identity, luồng lợi ích/chi phí theo nhóm | Ngưỡng/ràng buộc duyệt trước, fallback, công bằng theo nhóm |
| Tầng trình bày | API, dashboard, prototype công dân, Unity replay khi cần | Snapshot versioned, UX và khung hình được đo |
| Thực nghiệm/bảo vệ | Kế hoạch phân tích, chạy đã duyệt, UX thật, báo cáo | Giữ bằng chứng, kết quả không đạt, hạn chế và tài liệu nguồn |

Lộ trình Word đề xuất 20 tuần và các milestone G1–G11. Kế hoạch học thuật trong đề cương ghi 12/2026–06/2027. Chốt lịch và sản phẩm nghiệm thu với GVHD trước khi dùng lịch kỹ thuật như cam kết. [Nguồn](REFERENCES.md).

## Research Defense Mode

Phase 03D đã có CLI offline tạo run S0/S1, chọn controller, profile, trips và seed, hiển thị tiến độ và xuất replay theo thời gian. Mốc sau bổ sung trải nghiệm hai kịch bản cạnh nhau, replay không cần chạy SUMO, state và quyết định có quality, provenance và timestamp, cùng export. Mode LIVE SIMULATION và RECORDED REPLAY phải có tên rõ. Thiếu tài nguyên hoặc gặp lỗi thì hiển thị trạng thái, cho phép chuyển sang recording đã kiểm checksum. [Đặc tả](../reports/phase03d/RESEARCH_DEFENSE_MODE_SPEC.md)

## Phase 03D.5 · lộ trình đang đề xuất

[Master Roadmap từ 00 đến 09](../reports/phase03d5/REVISED_MASTER_ROADMAP.md) là lộ trình mới để xem xét. [Track A](../reports/phase03d5/DESIGN_MASTER_ROADMAP.md) liên kết lịch ĐC, người dùng thật và token/Figma với mốc tích hợp. [Kế hoạch 03E.0–03E.3](../reports/phase03d5/PHASE_03E_REVISED_DEVELOPMENT_PLAN.md) chờ phê duyệt, bắt đầu bằng kiểm chứng mạng và mở rộng từng cổng. Đặc tả [Defense Mode đã rà soát](../reports/phase03d5/RESEARCH_DEFENSE_MODE_SPEC.md) mở rộng bản CLI Phase 03D. Giữ lộ trình phía trên làm lịch sử quyết định.
