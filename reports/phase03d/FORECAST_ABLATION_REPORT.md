# Ablation forecast-on và forecast-off

| Phép đo | Kết quả |
|---|---:|
| Cặp ghép seed và nhu cầu | 5 |
| Inference batches, hai horizon | 208 |
| Predictions trả về, H5 + H15 | 416 |
| Gốc cạnh-phút H5 có mô hình AVAILABLE | 208 |
| H5 đủ cổng dùng vào pressure | 207 |
| H5 ngoài miền train / không có gốc quan sát | 1 / 376 |
| Quyết định có term H5 khác 0 trong log | 1.044 / 3.540 |
| Target xanh hoặc duration đã chấp thuận thay đổi | 0 |
| Chuỗi tín hiệu actual và KPI byte-identical giữa off/on | 5/5 cặp |

Cơ chế algebra của pilot giải thích vì sao có inference nhưng không có tác động. Chỉ cạnh ra `1508462063` có tốc độ phút hợp lệ trong các run. Mỗi pha dùng movement đến cạnh đó với trọng số 1/2. Cùng term H5 trừ đều vào hai điểm pha nên triệt tiêu trong chênh lệch điều khiển. Cạnh ra `1416277570` không có speed phút hợp lệ trong cửa sổ pilot. Khi audit một site mới cần kiểm observability trên các hướng có hiệu ứng khác nhau trước đăng ký test. Policy và trọng số không được chỉnh theo kết quả pilot này.

Kiểm forecast hậu nghiệm t+h trên các phút cạnh còn nhãn trong S1. H5 n=170, HistGB MAE 1,937 km/h so với Persistence 2,144. H15 n=136, HistGB 1,969 so với 2,344 km/h. Cả 5 run có nhãn; đây là nhóm có coverage trên một cạnh, không đo độ chính xác trên mọi trạng thái S1. Sai số thấp hơn không tạo được khác biệt điều phối ở cấu hình này. [Giao thức tích hợp](FORECAST_ASSISTED_CONTROL_REPORT.md) · [Bằng chứng](EVIDENCE_INDEX.md)
