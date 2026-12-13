# Năm Dashboard Smart Traffic

Các màn hình bám BC `3.6, `5.4 và Hình 5.1–5.5. Hiện có nguồn run/KPI/snapshot/decision và replay CLI, năm UI đều ở mức đặc tả. Luồng tổng quan → khu vực → nút giao, phù hợp ba vai trò điều hành, phân tích và lãnh đạo. Trạng thái chung có loading skeleton, empty xác thực bằng nguồn, stale giữ timestamp, error có truy vết và retry, offline mở replay hoặc last valid snapshot. Timeout/unknown không tô xanh. Mọi KPI ghi scope, run ID, data class, unit, window và provenance.

| ID / tác vụ | Wireframe, thành phần và dữ liệu | Nghiệm thu |
|---|---|---|
| D01 Trung tâm | Bản đồ 60%, KPI trên, cảnh báo phải, lớp speed/queue/incident, tình trạng AI, filter run/time/area. Input `RunSummary, EdgeMetrics, Alert, ForecastHealth`. | Lọc cùng đồ thị, đi sâu 3 cấp, hover/keyboard hoặc chọn bảng thay bản đồ, KPI thiếu có N/A. |
| D02 Nút giao | Panel phase/remaining, E2/queue theo hướng, số xe, snapshot minh họa thay CCTV thật. Thẻ đề xuất AI có lý do, coverage/status, preview và approve mô phỏng. Input `SignalSnapshot, QueueSeries, Decision, ScenarioPreview`. | Lịch sử trace đúng actual, kiểm stale/unknown, viện dẫn reason và mức độ khả dụng. Approve trong mock role và vẫn qua Safety Gate. |
| D03 Làn ưu tiên | Strip map/mặt cắt, list layover từng làn, điều kiện V/C và tỷ lệ người, countdown, transitions/ảnh hưởng nhóm. Input `LaneState, Capacity, PersonShare, FairnessSummary`. | Kiểm các state/hủy/fallback, projected và actual tách, không hiển thị lane available khi nguồn thiếu. |
| D04 Scenario Lab | Hai khung đồng bộ camera/timeline, Mirror/Forecast/What-if, run state, demand/seed/AI, delta. Input `RunManifest, ReplayFrame, ScenarioConfig, PairedKpi`. | Chạy và phát lại mở riêng; có cùng nền cặp và flag cho điều kiện lệch; KPI + minh chứng xuất lại. |
| D05 Báo cáo KPI | Xu hướng theo kỳ có dữ liệu, S0–S3, đối chứng on/off, fairness, KPI kỹ thuật và nghiên cứu, export. Input `KPIWindow, Cohort, EffectEstimate, EvidenceIndex`. | Chỉ nêu CI khi đủ, giữ missing/error/negative. Xuất CSV và manifest + checksum. Không tạo xu hướng 12 tuần khi chưa có. |

Research Defense Mode bổ sung luồng chạy lại và cấu hình demo từ D04/D05, đồng thời tái dùng D01/D02 để quan sát. Prototype Figma nghiệm thu trước khi triển khai React. Không tích hợp camera người thật, cảm biến vật lý hoặc lệnh giao thông thật. [Hợp đồng hệ thống](REVISED_SYSTEM_ARCHITECTURE.md)
