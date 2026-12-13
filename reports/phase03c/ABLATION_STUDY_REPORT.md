# Ablation trên validation

Tất cả biến thể được đo cùng 5.071 khóa H5 và 3.061 khóa H15, 9 epoch tối đa và patience 3 cho mô hình neural. Các khóa cùng mốc ≥30 phút, cùng dữ liệu, và cùng mục tiêu tốc độ. Trọng số đầu theo seed 381, trừ thử seed 382 với cấu hình chính. Tabular HistGB bật/tắt sáu trường giá trị/count lân cận trên cùng khóa. Các thử nghiệm nhỏ chỉ có một thay đổi cụ thể trên cấu hình gốc.

| Biến thể | H5 MAE km/h | H15 MAE km/h |
|---|---:|---:|
| STGCN đầy đủ | 4,695 | 4,885 |
| Temporal-only | 4,687 | 4,887 |
| Directed, bỏ spatial | 4,683 | 4,852 |
| Không mask, giữ mức điền trung bình | 4,737 | 4,831 |
| LOCF trong cửa sổ, vẫn giữ mask | 4,635 | 4,833 |
| STGCN 10 / 30 phút | 4,712 / 4,730 | 4,822 / 4,878 |
| STGCN 8 / 18 run train | 4,793 / 4,695 | 5,019 / 4,885 |
| LSTM 10 / 15 / 30 phút | 4,733 / 4,722 / 4,652 | 5,059 / 5,049 / 4,926 |
| HistGB có / thiếu giá trị + count lân cận | 4,823 / 4,756 | 5,394 / 5,400 |

Temporal-only và graph khác ít. Directed-only và causal LOCF đáng kiểm lại với nhiều seed. Mask có ảnh hưởng khác chiều giữa hai horizon. Điểm 8 run dùng 8 ID đầu theo thứ tự cố định, nên hiệu ứng lượng và thành phần dữ liệu cùng thay đổi. Learning curve hai điểm chưa chứng minh bão hòa. Biến thể đạt MAE thấp hơn ở validation chỉ là kết quả ablation, các cấu hình chính đã đăng ký dùng để báo cáo holdout. [Bằng chứng](EVIDENCE_INDEX.md)
