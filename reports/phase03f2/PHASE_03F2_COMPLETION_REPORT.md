# Nghiệm thu kỹ thuật Phase 03F.2 · 14/12/2026

**Hoàn tất pilot S3 và DPLA trong mạng SUMO tổng hợp.** Đã xác minh gói 03F.1 với 169 checksum nội bộ, 139 hồi quy preflight và tái lập mới 14 tệp. 03F.2 có registry hai cách giải kích hoạt, network hai chiều, observer, person-flow, trigger, FSM, safety/readback và khôi phục. CMS, routing/departure và hai signal controllers được ghép vào S3 trong scope mô phỏng.

- **15/15 lượt độc lập hoàn tất**, 8.370/8.370 lượt chuyến đến đích. Hai trong ba seed S3 kích hoạt rồi trả làn. Một seed hủy hai lần chờ. Không ghi collision/teleport hoặc class sai thực trong các lượt chính.
- **Tác động S3–S2 khác dấu.** Chênh khi cộng người-giây là 0, +4.036 và −1.910. Nhóm không ưu tiên hoặc chưa phân cấp tăng +1.678 và +1.121 người-giây ở hai lượt kích hoạt. Một chuyến xấu hơn 45 giây. ROU-10/H5 vẫn BLOCKED.
- **16 lượt độ nhạy và 12 lượt lỗi.** Có 4 fail-stop dự kiến, giữ đủ manifest và censored. 163/163 kiểm thử PASS, 7 contract examples đạt schema. Hai seed tái lập đúng 8 scientific streams và lane timeline sau chuẩn hóa.
- **Bàn giao 34 báo cáo**, code, chính sách, network, actual trace, 7 biểu đồ, RTM 111 ID và kế hoạch 03G.

Giữ nguyên Văn Thánh V2, HistGB, clustering và Phase 03F.1. GVHD cần chốt policy, capacity và fairness margin. S3 Văn Thánh vẫn BLOCKED và Phase 03G chưa bắt đầu.

- [Nguồn và policy](DPLA_RELATED_WORK_REPORT.md) · [CMS alignment](CMS_DPLA_POLICY_ALIGNMENT.md) · [Registry](DPLA_POLICY_REGISTRY.md) · [Kiến trúc](DPLA_ARCHITECTURE.md)
- [Mạng](DPLA_SYNTHETIC_NETWORK_REPORT.md) · [Eligibility](LANE_ELIGIBILITY_REPORT.md) · [Flow](CAPACITY_PERSON_FLOW_REPORT.md) · [Trigger](DPLA_TRIGGER_SPECIFICATION.md) · [FSM](DPLA_STATE_MACHINE.md)
- [Safety Gate](DPLA_SAFETY_GATE_REPORT.md) · [Warning](LANE_WARNING_AND_CLEARING_REPORT.md) · [Recovery](SAFE_RETURN_AND_FALLBACK_REPORT.md) · [SUMO](SUMO_DPLA_INTEGRATION_REPORT.md) · [Actual state](ACTUAL_LANE_STATE_TEST_REPORT.md)
- [S3](S3_INTEGRATION_STATUS.md) · [Giao thức](S3_EXPERIMENT_PROTOCOL.md) · [Kết quả](S3_PILOT_RESULTS.md) · [Ablation](DPLA_ABLATION_REPORT.md) · [Người-giây](DPLA_PERSON_DELAY_REPORT.md) · [Công bằng](DPLA_FAIRNESS_REPORT.md)
- [Độ nhạy](DPLA_SENSITIVITY_REPORT.md) · [Tiêm lỗi](DPLA_FAULT_INJECTION_REPORT.md) · [Giải thích](DPLA_EXPLAINABILITY_REPORT.md) · [Benchmark](DPLA_BENCHMARK.md)
- [Contract](DPLA_DATA_CONTRACT.md) · [Dashboard](DASHBOARD_DPLA_SPECIFICATION.md) · [Citizen](CITIZEN_APP_DPLA_SPECIFICATION.md) · [Unity](UNITY_DPLA_INTEGRATION_SPEC.md)
- [Demo](DPLA_RESEARCH_DEFENSE_DEMO.md) · [Test](PHASE_03F2_TEST_REPORT.md) · [Tái lập](REPRODUCIBILITY_REPORT.md) · [Blockers](REMAINING_BLOCKERS.md) · [03G](PHASE_03G_DEVELOPMENT_PLAN.md)
