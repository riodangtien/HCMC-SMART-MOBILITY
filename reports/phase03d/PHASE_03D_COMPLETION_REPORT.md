# Nghiệm thu kỹ thuật Phase 03D

HCMC Smart Mobility · 13/12/2026 (Asia/Bangkok) · Văn Thánh PROVISIONAL · SUMO 1.29.0.

**S1 hoạt động trong mô phỏng tại nút `2146838337`.** Đã chạy 25 lượt pilot theo 5 cặp profile/tải/seed và 5 policy, thêm một lượt lặp tái lập. Cả 25 lượt đạt 100% hoàn tất, 0 vi phạm tín hiệu quan sát và 0 vehicle collision involvements. Suite cuối đạt 53/53, gồm 34 hồi quy. Forecast-on/off cho cùng quyết định điều chỉnh, chuỗi trạng thái tín hiệu và KPI trên cả 5 cặp.

| Mốc | Kết quả và tài liệu |
|---|---|
| M03D.1–M03D.4 | [Kiểm thử](PHASE_03D_TEST_REPORT.md) · [Audit mạng](SIGNAL_NETWORK_AUDIT.md) · [Observer và kiến trúc](TRAFFIC_CONTROLLER_ARCHITECTURE.md) · [Safety Gate](SAFETY_GATE_REPORT.md) |
| M03D.5–M03D.8 | [Fixed-time](FIXED_TIME_CONTROLLER_REPORT.md) · [Actuated](ACTUATED_CONTROL_REPORT.md) · [Max-pressure](MAX_PRESSURE_REPORT.md) · [Forecast-assisted](FORECAST_ASSISTED_CONTROL_REPORT.md) |
| M03D.9–M03D.10 | [Thiết kế pilot](CLOSED_LOOP_EXPERIMENT_REPORT.md) · [KPI S0/S1](S0_S1_COMPARISON.md) · [Forecast ablation](FORECAST_ABLATION_REPORT.md) · [Công bằng](TRAFFIC_FAIRNESS_REPORT.md) |
| M03D.11–M03D.12 | [Fault injection](FAULT_INJECTION_REPORT.md) · [Actual signal safety](SIGNAL_SAFETY_TEST_REPORT.md) · [Benchmark](CONTROLLER_BENCHMARK.md) · [Tái lập](REPRODUCIBILITY_REPORT.md) · [Đặc tả demo](RESEARCH_DEFENSE_MODE_SPEC.md) · [CLI và replay](DEMO_FOUNDATION_REPORT.md) |
| M03D.13 | [Giới hạn](REMAINING_BLOCKERS.md) · [Kế hoạch 03E](PHASE_03E_DEVELOPMENT_PLAN.md) · [Chỉ mục bằng chứng](EVIDENCE_INDEX.md) |

| Tiêu chí người dùng | Kết quả kỹ thuật |
|---|---|
| 1–8: regression, audit, chọn site, observer, gate, fixed, actuated và pressure | PASS trong phạm vi fixture và một site |
| 9–10: forecast-assisted và đối chứng on/off | PASS về tích hợp và thiết kế. Chênh lệch tác động của forecast bằng 0 trên các cặp đã chạy. |
| 11–19: cặp seed, KPI, fairness, lỗi/fallback, log, chuyển pha, benchmark, tái lập, hình | PASS với giả định và giới hạn nêu trong từng báo cáo |
| 20–22: nền tảng demo/replay, giới hạn khoa học, kế hoạch 03E | PASS |
| Ứng dụng nhiều nút, hiệu chỉnh hiện trường, tải 5.000 và kiểm chứng người đi bộ | BLOCKED hoặc N/A tùy điều kiện. Xem báo cáo giới hạn. |

Thời gian toàn cohort ở run chiều 2.500 chuyến tăng **21,064 s (+7,44%)** với pressure/forecast-on so với S0, dù một số hướng tại nút thí điểm giảm wait. Kết quả mô tả không hỗ trợ tuyên bố S1 luôn cải thiện giao thông. Phase 03E chờ nghiệm thu riêng.
