# Kết quả pilot độc lập trên synthetic-chain-v1

60/60 lượt hoàn thành tác vụ mô phỏng. Cả 12 bộ demand có hash giống nhau qua năm policy. Bảng là trung bình không trọng số của 12 chênh lệch cặp, giây cho chuyến hoàn thành.

| Đối chiếu | Mean Δ | Min | Max |
|---|---:|---:|---:|
| Actuated − fixed | −24,858 | −88,378 | +50,982 |
| Max-pressure − fixed | −43,927 | −167,648 | −6,530 |
| Forecast-off − fixed | −43,927 | −167,648 | −6,530 |
| Forecast-on − fixed | −40,181 | −185,614 | +1,084 |
| Forecast-on − forecast-off | +3,746 | −20,078 | +34,904 |

Forecast-on chậm hơn forecast-off ở 8/12 cặp. Ở cùng đối chiếu, P95 scheduled→arrival cao hơn trung bình 23,585 s; person-delay cận dưới tăng 2.536,87 person·s một lượt, completion giảm trung bình 0,042 điểm phần trăm. Max-pressure và forecast-off cho cùng mean ở từng cặp, cho thấy ngưỡng phản hồi riêng trong fixture chưa tạo cải thiện quan sát được so với đối áp cục bộ. Không chọn policy tốt nhất từ trung bình gộp.

Các case 500 chuyến hoàn thành chuyến 100%. Cực tiểu ở morning 1.000 là 94,3%; morning 2.500 là 60,96%, afternoon 2.500 là 74,84%. Ở tải cao, nhiều chuyến phải kiểm duyệt phải tại cutoff, nên không suy mean chuyến hoàn thành là KPI toàn cohort. Không có teleport, collision involvement hoặc vi phạm actual signal. Dữ liệu trong `fixture-run-kpis.csv`, `fixture-paired-deltas.csv`, `fixture-paired-by-cell.csv` và manifest từng lượt. Kết quả fixture và holdout một nút V2 là hai thí nghiệm độc lập.
