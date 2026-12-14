# Bàn giao Phase 03F.1 · 14/12/2026

**Nguyên mẫu CMS theo chuyến đã qua nghiệm thu kỹ thuật trong phạm vi nghiên cứu mô phỏng.** Có registry tham chiếu và ba biến thể trọng số, bốn phép đối chiếu cấp, nhánh P0 độc lập với điểm, giải thích/consent/expiry/purge, mock appeal, person-delay lịch sử, hợp đồng Citizen/Dashboard và demo CLI.

- 480 ca synthetic. Reference xác định được 82 điểm, 300 partial, 54 conflict, 44 unavailable. Trong 38 ca có thể so cấp theo hai nguồn, 26 ca khác cấp.
- F=0 cho 198 điểm đầy đủ, gồm 47/118 chuyến fixed. Reference có 0/118 chuyến fixed đủ điểm. Đây là độ nhạy của fixture.
- Đọc sáu run 03E.2. Văn Thánh V2 S2–S1 có +0,33 giây mean delay, cá biệt +62 giây. Không quy baseline này cho CMS.
- 139/139 kiểm thử, 14/14 tệp khoa học tái lập, 480 trip và 2.794 claim qua kiểm schema. Giữ nguyên 111 mã RTM. 03E.3 source/evidence vẫn bảo toàn.

GVHD chưa xác nhận trọng số, thứ tự ưu tiên hoặc fairness margin. ROU-06 và ROU-10 BLOCKED; DPLA ở mức readiness, 03F.2 chờ yêu cầu ủy quyền riêng.

- [Nguyên tắc](CMS_RESEARCH_PRINCIPLES.md) · [Công trình](CMS_RELATED_WORK_REPORT.md) · [Kiến trúc](CMS_ARCHITECTURE.md) · [Trip](TRIP_CONTEXT_MODEL.md) · [Claims](SYNTHETIC_CLAIMS_SPECIFICATION.md)
- [Công thức](CMS_FORMULA_SPECIFICATION.md) · [Registry](CMS_WEIGHT_REGISTRY.md) · [Ngưỡng](CMS_THRESHOLD_POLICY_REPORT.md) · [Ngữ cảnh](CONTEXTUAL_PRIORITY_POLICY_REPORT.md) · [Quyết định](CMS_POLICY_CONFLICTS_AND_DECISIONS.md) · [P0](P0_EMERGENCY_RULE_REPORT.md)
- [Giải thích](CMS_EXPLAINABILITY_REPORT.md) · [Person-delay](PERSON_DELAY_EVALUATION_REPORT.md) · [Đồng thuận](CMS_PRIVACY_AND_CONSENT_REPORT.md) · [Vòng đời](CMS_EXPIRATION_AND_PURGE_REPORT.md) · [Khiếu nại](MOCK_APPEAL_WORKFLOW.md)
- [Độ nhạy](CMS_WEIGHT_SENSITIVITY_REPORT.md) · [Fairness](CMS_FAIRNESS_REPORT.md) · [Giao thức](CMS_EXPERIMENT_PROTOCOL.md) · [Kết quả](CMS_EXPERIMENT_RESULTS.md) · [Benchmark](CMS_BENCHMARK.md)
- [Data contract](CMS_DATA_CONTRACT.md) · [Citizen](CITIZEN_APP_CMS_SPECIFICATION.md) · [Demo và tái lập](CMS_RESEARCH_DEFENSE_DEMO.md) · [Test](PHASE_03F1_TEST_REPORT.md)
- [Tích hợp dự kiến](CMS_DPLA_INTEGRATION_SPECIFICATION.md) · [DPLA readiness](DPLA_READINESS_REPORT.md) · [Blockers](REMAINING_BLOCKERS.md) · [Kế hoạch 03F.2](PHASE_03F2_DEVELOPMENT_PLAN.md)
