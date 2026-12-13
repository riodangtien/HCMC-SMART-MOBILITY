# Đánh giá dự báo tốc độ

| Horizon | Hàng có mẫu tại origin và còn đủ thời gian | Cặp chấm điểm | Loại khỏi mẫu origin | Phủ trên lưới edge-time đầy đủ | MAPE n |
|---|---:|---:|---:|---:|---:|
| 5 phút | 99.725 | 73.196 | 26.529 (26,60%) | 73.196 / 423.356 (17,29%) | 72.681 |
| 15 phút | 83.794 | 57.471 | 26.323 (31,41%) | 57.471 / 345.676 (16,63%) | 57.076 |

Bảng tra cả `future_beyond_cutoff_rows` (3.356 tại H5, 19.287 tại H15 trên test). Không trộn origin sau cutoff với trường hợp mất nhãn trong cửa sổ. MAE/RMSE/WAPE tính trên các cặp hợp lệ; MAPE chỉ lấy |target| ≥1 m/s, loại thêm 515 và 395 cặp để tránh mẫu số gần 0.

### Ví dụ phân tầng H15

| Nhóm | n | Persistence MAE | RF MAE |
|---|---:|---:|---:|
| Profile afternoon | 20.317 | 4,49 | 3,80 |
| Profile dense | 6.596 | 4,48 | 3,71 |
| Profile morning | 6.831 | 4,63 | 3,99 |
| Profile offpeak | 23.727 | 4,27 | 3,56 |
| Tải 500 | 6.831 | 4,63 | 3,99 |
| Tải 1000 | 6.596 | 4,48 | 3,71 |
| Tải 2500 | 44.044 | 4,37 | 3,67 |
| Lúc dự báo tốc độ <50% giới hạn | 13.543 | 6,49 | 5,24 |
| Lúc dự báo tốc độ ≥50% giới hạn | 43.928 | 3,77 | 3,24 |

Các đoạn trọng tâm H15: Điện Biên Phủ RF 3,58 so với 4,38 km/h (7.323 cặp); Nguyễn Hữu Cảnh 4,88 so với 5,43 (9.157); Nguyễn Gia Trí 9,11 so với 10,50 (72). Mẫu yếu ở Nguyễn Gia Trí và phút muộn khi xả tải cần đọc cùng số cặp. `metrics.csv` có tất cả road type, run, cửa sổ 30 phút, congestion, tải và trục. Các nhóm tải và profile có thể cùng phụ thuộc một run, không dùng các khác biệt này để suy luận nhân quả.

Bản đồ sai số H15 có 1.001 cạnh chấm được theo cùng cohort. Thời điểm, horizon, dataset, model version và nguồn đọc nằm trong plot provenance. [Biểu đồ](../../outputs/phase03ab-model-plots/forecast-evaluation.png) · [Bản đồ sai số](../../outputs/phase03ab-model-plots/forecast-error-map.png).
