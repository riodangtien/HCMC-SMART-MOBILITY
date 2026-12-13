# Bàn giao Phase 03A–03B · HCMC Smart Mobility

**Hoàn thành nền tảng dữ liệu và dự báo CPU trên mô phỏng.** Có 16 run độc lập được nhận (8 train / 4 validation / 4 test), dataset 399.980 hàng và 10 artifact từ hai horizon. Random Forest có MAE test thấp nhất 3,602 và 3,714 km/h; HistGB có RMSE test thấp nhất và MAE validation thấp nhất. Cả hai so với Persistence trên tập edge-time hợp lệ, không ngoại suy thành độ chính xác tại Văn Thánh thực tế.

Lượt 10.000 chuyến kéo dài thời gian xả tải vẫn không đạt cổng. Trong dataset chính, hai lượt chiều 5.000 bị loại và được giữ bằng chứng; test đủ bốn profile nhờ lượt chiều 2.500, chưa có test 5.000 đạt cổng. Tỷ lệ phủ lưới test được chấm là khoảng 17,29% và 16,63% tại H5/H15. Địa bàn vẫn **PROVISIONAL**.

| # | Tiêu chí nghiệm thu | Trạng thái | Minh chứng |
|---:|---|---|---|
| 1 | Regression Phase 02 | PASS | 14/14 preflight và regression trong 23 test cuối |
| 2 | Báo cáo quá tải | PASS | Chẩn đoán tuyến, lối nhập và thí nghiệm chỉ đổi cutoff |
| 3 | Chất lượng dữ liệu | PASS | Kiểm lại 39.160 hàng, null/partial/key/coverage |
| 4 | Dataset Generator | PASS | Stage pilot/extension, plan và ledger từ chối |
| 5 | Nhiều run độc lập | PASS | 16 accepted, seed duy nhất |
| 6 | Dataset version | PASS | Version, schema, SHA-256, graph và metadata |
| 7 | Không phát hiện rò rỉ | PASS | Lag đúng t, nhãn exact, bộ test và holdout run |
| 8 | Train/validation/test phù hợp | PASS | 8/4/4 ở H5/H15, phạm vi test tải tối đa 2.500 |
| 9 | Persistence và Historical Median | PASS | Cả hai ở mọi horizon chính |
| 10 | Machine learning CPU | PASS | Ridge, Random Forest và HistGB |
| 11 | So sánh công bằng | PASS | Cùng cặp chấm điểm, đơn vị và nguyên tắc null |
| 12 | Kết quả test | PASS | Bảng metrics và phân tầng |
| 13 | Save/load | PASS | 10 artifact có version/checksum và thử nạp lại |
| 14 | Hình từ dữ liệu | PASS | 8 ô biểu đồ và 2 bản đồ cạnh dùng đầu ra |
| 15 | Tái lập | PASS | 4 tệp dataset cùng hash, 1.305.600 dự báo lặp trong dung sai |
| 16 | Benchmark | PASS | Cổng batch, tài nguyên, fit/predict/latency/RSS |
| 17 | Giới hạn nghiên cứu | PASS | Dữ liệu mô phỏng, chưa kiểm chứng hiện trường, không suy luận thống kê từ 4 run |
| 18 | Kế hoạch AI nâng cao | PASS | ARIMA, LSTM, STGCN và DCRNN, chưa huấn luyện |

**18/18 tiêu chí kỹ thuật có minh chứng.** Giữ nguyên Phase 00/01/02. Phase 03C chờ nghiệm thu. Chưa triển khai S1/S2/S3, API thực, Dashboard, ứng dụng, Unity, STGCN GPU hay 120 lượt thực nghiệm chính thức.

## Hồ sơ

- [Quá tải](OVERLOAD_DIAGNOSTIC_REPORT.md) · [Chất lượng dữ liệu](DATA_QUALITY_REPORT.md) · [Sinh dữ liệu](DATASET_GENERATION_REPORT.md) · [Split](DATASET_SPLIT_REPORT.md) · [Feature](FEATURE_ENGINEERING_REPORT.md)
- [Huấn luyện](MODEL_TRAINING_REPORT.md) · [So sánh](AI_MODEL_COMPARISON.md) · [Đánh giá](FORECASTING_EVALUATION_REPORT.md) · [Thống kê](AI_STATISTICAL_ANALYSIS.md) · [Benchmark](AI_BENCHMARK_REPORT.md)
- [Kiểm thử](PHASE_03AB_TEST_REPORT.md) · [AI nâng cao](ADVANCED_AI_RESEARCH_PLAN.md) · [Điều kiện còn lại](REMAINING_BLOCKERS.md) · [Kế hoạch 03C](PHASE_03C_DEVELOPMENT_PLAN.md) · Bằng chứng trong outputs của repo và gói ZIP bàn giao
