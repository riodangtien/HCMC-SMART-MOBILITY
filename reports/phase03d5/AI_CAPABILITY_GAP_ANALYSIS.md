# Khoảng cách năng lực AI

| Hạng mục | Trạng thái / minh chứng | Bước và điều kiện |
|---|---|---|
| ARIMA, Random Forest, HistGB | IMPLEMENTED trên cohort 03C; ARIMA hạn chế số cạnh đủ lịch sử; HistGB chạy live SUMO và artifact H5/H15 hash khớp | Đối chứng theo cùng holdout và khóa. Giữ lựa chọn engine đã ký. |
| LSTM, STGCN | IMPLEMENTED offline. STGCN là biến thể edge-as-node trên 64 cạnh; không mặc định thắng trên toàn mạng | Ablation temporal-only/graph/mask, mở rộng khi benchmark coverage. |
| Phân loại tình trạng và ma trận nhầm lẫn | PARTIALLY IMPLEMENTED feature nhị phân; NOT IMPLEMENTED classifier 3 lớp hoặc confusion matrix | Chốt ontology tách 3 lớp BC Bảng 4.10, 4 bands UI Bảng 5.1, UNKNOWN quality. Nhãn nguồn và ma trận độc lập, macro-F1, recall ùn tắc và lỗi nhầm thành thông thoáng. |
| Clustering hành vi, nút giao, trục đường | NOT IMPLEMENTED. BC `3.4/4.5 chỉ mô tả và cho kết quả tham chiếu | Phase 03E.3, chỉ data hợp lệ/ẩn danh, hồ sơ V/C 24h cần năng lực xác minh, curve theo hướng dùng coverage đầy đủ. Công bố cụm tổng hợp; không đưa cluster vào CMS. |
| K-means, hierarchical Ward, Silhouette, Davies–Bouldin, UMAP/PCA | NOT IMPLEMENTED workflow. sklearn có sẵn; UMAP chưa có trong runtime | Chuẩn hóa/mã hóa mode/giờ vòng tròn, thử k, stability theo seed/resample, ARI/NMI hoặc match permutation. PCA/UMAP chỉ hỗ trợ hiển thị, không chứng minh cụm. |
| Giải thích quyết định và SHAP | PARTIALLY IMPLEMENTED log queue, proposed/approved, fallback/reason; NOT IMPLEMENTED SHAP | Giải thích rule từ trace. Với HistGB thử permutation trên validation và SHAP nếu tăng thông tin. Giải thích dự báo không là giải thích nhân quả của điều khiển. |
| Điều khiển thích ứng | IMPLEMENTED một site và fixture, cổng fail-safe; BLOCKED nhiều site | Audit 03E.0, độc lập kết quả 03D. |
| Forecast-assisted | IMPLEMENTED luồng và đối chứng; hiệu ứng on/off bằng 0 trong pilot | Tách support, phase informativeness và drift để thiết kế phép thử mới. |
| RL | FUTURE EXTENSION, định hướng BC `2.5 | Chỉ nghiên cứu đối chứng khi state/reward, chi phí seed, safety và baseline rule-based đủ. Actuated/pressure là thuật toán quy tắc. |
| Routing, giờ khởi hành | NOT IMPLEMENTED, demand route generation là nền mô phỏng | Phase 03E.1/.2, so baseline static/time model, route legality, ETA uncertainty, sự thay đổi tham gia/tuân thủ. |

## Feasibility H30/H60 từ dữ liệu đã khóa

Chỉ đếm cặp có tốc độ tại `t` và `t+h` cùng run/edge, đúng phút, không train, không dùng test để chọn mô hình. Mẫu số là gốc có speed theo split. Kết quả không phải tỷ lệ phủ toàn lưới.

| Horizon | Train | Validation | Holdout |
|---|---:|---:|---:|
| H5 | 380.312 (74,15%) | 142.738 (73,54%) | 143.543 (79,33%) |
| H15 | 303.958 (59,26%) | 112.593 (58,01%) | 116.914 (64,61%) |
| H30 | 179.056 (34,91%) | 64.458 (33,21%) | 72.557 (40,10%) |
| H60 | 12.595 (2,46%, 13/18 run) | 3.573 (1,84%, 5/7 run) | 5.759 (3,18%, 4/5 run) |

H30 qua bước kiểm tồn tại nhãn, chưa đạt cổng coverage theo profile/tải/cạnh hoặc đủ history. H60 nhãn hiếm và lệch về run dài, cần batch mới có cửa sổ quan sát và holdout mới. Sau khi đủ dữ liệu, đăng ký lookback + embargo, baseline Persistence/Historical, nguồn thời tiết/sự cố nếu có quyền, MAE/RMSE/MAPE ngưỡng >1 m/s hoặc theo protocol revalidated, WAPE/coverage và backtests theo rolling origin khi áp dụng. [Rolling origin](https://otexts.com/fpp3/tscv.html)
