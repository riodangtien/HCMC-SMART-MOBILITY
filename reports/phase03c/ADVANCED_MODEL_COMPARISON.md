# So sánh tám mô hình trên khóa holdout chung

| Model | H5 MAE | H5 RMSE | H5 MAPE % | H5 WAPE % | H15 MAE | H15 RMSE | H15 MAPE % | H15 WAPE % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Persistence | 5,951 | 9,533 | 30,46 | 18,16 | 5,396 | 9,467 | 25,70 | 16,35 |
| Historical Median | 7,884 | 13,665 | 56,94 | 24,06 | 7,324 | 12,811 | 47,79 | 22,20 |
| Ridge | 4,945 | 7,845 | 26,25 | 15,09 | 5,271 | 8,313 | 26,22 | 15,97 |
| Random Forest | 4,852 | 7,571 | 25,73 | 14,80 | 5,228 | 8,176 | 26,17 | 15,84 |
| HistGB | 4,908 | 7,591 | 25,95 | 14,98 | 5,337 | 8,272 | 25,95 | 16,18 |
| ARIMA | 5,309 | 8,600 | 27,60 | 16,20 | 5,560 | 9,269 | 26,94 | 16,85 |
| LSTM | 4,802 | 7,875 | 24,68 | 14,65 | 4,922 | 8,539 | 24,03 | 14,92 |
| STGCN | 4,833 | 7,862 | 26,37 | 14,75 | 4,826 | 8,175 | 25,29 | 14,62 |

MAE/RMSE tính km/h. MAPE áp dụng cho nhãn tốc độ ≥1 m/s, có mẫu số trong CSV. WAPE là tổng |error| chia tổng |actual|. 4.555 khóa H5 và 3.074 khóa H15; khóa (run, edge, t, horizon) khớp cả tám model. LSTM có MAE H5 thấp nhất và RMSE cao hơn HistGB ở cả hai horizon. ARIMA kém Persistence theo MAE H15. STGCN H15 có MAE thấp nhất trong cohort, trong khi ablation temporal-only trên validation cho kết quả tương đương.

Trên toàn mạng, năm mô hình CPU được chấm lại ở đúng dataset V2. RF có MAE 3,711/4,001 km/h, HistGB 3,727/4,019 km/h và RMSE 6,063/6,678 km/h (thấp nhất). Kết quả full và subgraph nằm ở hai cohort khác nhau. Bảng chi tiết phân theo run, profile, mức tải, loại đường, tên nhóm trục, độ ùn tắc và vùng J1–J7. [Độ phủ](DATA_COVERAGE_REPORT.md) · [Bằng chứng](EVIDENCE_INDEX.md)
