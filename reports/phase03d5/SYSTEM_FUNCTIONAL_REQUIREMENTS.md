# Yêu cầu chức năng và sổ kịch bản S0–S3

| Kịch bản | Bật | Tắt / khóa trong so sánh | Hoàn thành và KPI |
|---|---|---|---|
| S0 | Cấu hình SUMO gốc, route nhu cầu đăng ký, fixed-time, observer, log | Adaptive, app recommendations, CMS/DPLA | Tái lập network/demand/seed, KPI toàn cohort, đủ safety |
| S1 | S0 + điều khiển thích ứng đã qua cổng. Tách actuated, pressure và forecast-on/off | Routing/giãn giờ, CMS, DPLA | Actual safety, fallback, KPI ghép cặp với S0, toàn mạng và nhóm hướng |
| S2 | S1 + gợi ý tuyến và giờ khởi hành, triển khai opt-in qua app demo | CMS/DPLA. Tách route-only, departure-only, cả hai | Đúng tuyến/giờ, cùng nhu cầu nền, đo acceptance/tuân thủ, network và fairness |
| S3 | S2 + CMS theo chuyến, AI Traffic Priority Engine và DPLA trong mô phỏng | Kết nối thật. Dùng cặp DPLA-off cùng chính sách nền để tách hiệu ứng | 100% log lifecycle, vượt gate và giữ fair guardrail; so S3–S2 và S3–S0 |

**Scenario contract đề xuất.** `scenario_id` và `variant_id`, `scenario_version`, network hash, demand config + planned-demand baseline hash, policy hash, forecast registry/data versions, seed, thời gian warm-up/clearing/cutoff, mode, participation/eligible/input acceptance/compliance, nhóm KPI và mẫu số, safety/fairness gates, version report và nguồn. Khi S2/S3 đổi route hoặc thời điểm, giữ cùng cohort/seed và ghi cả baseline demand lẫn danh sách can thiệp có hash. S0/S1 đặt participation/acceptance N/A nếu chức năng không bật. NDJSON hiện có giữ nguyên, contract mới chỉ ở thiết kế.

**Luồng chức năng.** GIS dựng mạng/định route hợp lệ, validator kiểm checksum và phase. Run service tạo/queue/dừng/sao cấu hình, giữ manifest dù failed. Observer và forecast engine lấy phút đã đóng, trả actual/predicted tách riêng, trạng thái UNKNOWN/UNAVAILABLE/FALLBACK hữu ích cho UI. Policy đề xuất; quyền người dùng giới hạn mock và Safety Gate quyết định thi hành trong SUMO. Sau đó phục vụ KPI, biểu đồ, logs, replay, export và checksum. Không có cờ UI có thể bỏ safety gate.

**Phân tích độ nhạy đề xuất.** Đăng ký mốc tham gia `0,10,20,30,40,50,60,70,80,90,100%` trong không gian mô phỏng; tách probability nhận, chấp nhận và thực sự theo gợi ý. Khóa các mức tuân thủ riêng theo khả năng ngân sách và nguồn, dùng chung seed/cơ cấu nhu cầu đủ điều kiện, công bố tất cả mẫu số, có không tham gia mặc định. Tỷ lệ 60% và 58,6% của BC là tham chiếu. [Ma trận truy xuất](RESEARCH_REQUIREMENTS_TRACEABILITY.md) · [Kế hoạch kiểm chứng](SCIENTIFIC_VALIDATION_PLAN.md)
