# So sánh mô hình trên test mô phỏng

Test chỉ có bốn run độc lập. Mỗi hàng cùng horizon dùng chung cặp edge-time, 73.196 cặp tại 5 phút và 57.471 tại 15 phút. MAE/RMSE tính bằng km/h; MAPE và WAPE bằng phần trăm.

| Horizon | Model | MAE | RMSE | MAPE | WAPE |
|---:|---|---:|---:|---:|---:|
| 5 phút | Persistence | 4,397 | 7,127 | 14,52 | 10,49 |
| 5 phút | Historical Median | 4,009 | 6,940 | 13,52 | 9,57 |
| 5 phút | Ridge | 3,730 | 5,798 | 12,60 | 8,90 |
| 5 phút | Random Forest | 3,602 | 5,661 | 12,23 | 8,60 |
| 5 phút | HistGB | 3,621 | 5,630 | 12,19 | 8,64 |
| 15 phút | Persistence | 4,412 | 7,188 | 14,80 | 10,54 |
| 15 phút | Historical Median | 4,076 | 7,056 | 14,00 | 9,74 |
| 15 phút | Ridge | 3,827 | 6,025 | 13,30 | 9,15 |
| 15 phút | Random Forest | 3,714 | 5,906 | 12,94 | 8,87 |
| 15 phút | HistGB | 3,737 | 5,854 | 12,80 | 8,93 |

**Random Forest có MAE test thấp nhất** 3,602 và 3,714 km/h, giảm 18,09% và 15,83% so với Persistence trên các cặp đã ghi. **HistGB có RMSE test thấp nhất** 5,630 và 5,854 km/h, đồng thời có MAE validation thấp nhất 4,221 và 4,975 km/h. Median lịch sử kém Persistence trên validation ở cả hai horizon dù tốt hơn trên test. Các thứ hạng khác nhau tùy tập và chỉ số, nên ghi cả hai.

HistGB là ứng viên tiếp tục dựa trên validation và chi phí CPU, Random Forest là đối chứng MAE. Giữ Persistence làm đường cơ sở. Không chọn lại hyperparameter bằng test. [Biểu đồ so sánh](../../outputs/phase03ab-model-plots/forecast-evaluation.png).
