# Nghiệm thu kỹ thuật Phase 03C

HCMC Smart Mobility · 13/12/2026 (Asia/Bangkok) · Văn Thánh PROVISIONAL · dữ liệu mô phỏng SUMO.

**Hoàn thành thực nghiệm kỹ thuật và bàn giao.** Dataset `traffic03c-v2-d5f271f0b4b27868` có 30 run độc lập theo seed của trình mô phỏng, 888.110 dòng edge-minute, chia 18 train / 7 validation / 5 final holdout. Hồi quy trước thay đổi 23/23. Suite cuối 34/34. Bốn checksum Parquet khớp khi dựng lại. LSTM và STGCN lặp cùng seed cho sai khác tối đa 0 m/s trên validation.

| Mốc | Kết quả | Báo cáo |
|---|---|---|
| M03C.1–3 | Preflight, dataset, chất lượng, final holdout mới | [Dataset V2](DATASET_V2_REPORT.md) · [Độ phủ](DATA_COVERAGE_REPORT.md) · [Holdout](FINAL_HOLDOUT_REPORT.md) · [Audit feature](FEATURE_AVAILABILITY_AUDIT.md) |
| M03C.4–7 | PyTorch CPU riêng, ARIMA, LSTM và STGCN 64 cạnh chạy được | [Runtime](DEEP_LEARNING_ENVIRONMENT.md) · [ARIMA](ARIMA_RESEARCH_REPORT.md) · [LSTM](LSTM_TRAINING_REPORT.md) · [Kiến trúc](STGCN_ARCHITECTURE.md) · [STGCN](STGCN_TRAINING_REPORT.md) |
| M03C.8–9 | Ablation validation, tám mô hình trên khóa chung | [Ablation](ABLATION_STUDY_REPORT.md) · [So sánh](ADVANCED_MODEL_COMPARISON.md) · [Thống kê](AI_STATISTICAL_ANALYSIS.md) · [Tài nguyên](AI_RESOURCE_BENCHMARK.md) |
| M03C.10–12 | Registry khóa, engine có fallback, suite và bàn giao | [Lựa chọn](MODEL_SELECTION_REPORT.md) · [Engine](FORECASTING_ENGINE_REPORT.md) · [Test](PHASE_03C_TEST_REPORT.md) · [Giới hạn](REMAINING_BLOCKERS.md) · [03D](PHASE_03D_DEVELOPMENT_PLAN.md) |

HistGB được giữ cho engine CPU toàn mạng theo validation, với Persistence khi tốc độ hiện tại hợp lệ và mô hình chính không dùng được. Trên 64 cạnh và khóa chung tám mô hình, LSTM có MAE H5 thấp nhất (4,802 km/h), STGCN có MAE H15 thấp nhất (4,826 km/h). Trên lưới holdout toàn mạng, chỉ 24,89% H5 và 24,37% H15 có cả tốc độ tại gốc và nhãn đích. Cohort tám mô hình H15 có 4/5 run vì run dense quá ngắn để tạo gốc sau cửa sổ công bằng 30 phút và nhãn H15. Kết quả kiểm chứng trong các run S0 đủ cổng chất lượng.

[Chỉ mục bằng chứng và lệnh tái tạo](EVIDENCE_INDEX.md)
