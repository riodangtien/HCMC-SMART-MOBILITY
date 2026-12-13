# So sánh S0 và S1

Thời gian trung bình từ lịch khởi hành đến arrival, hoặc cutoff nếu chưa hoàn tất, tính với toàn cohort. Delta giây là candidate trừ S0.

| Case | S0 (s) | Actuated Δ (s) | Pressure Δ (s) | Forecast-on Δ (s) |
|---|---:|---:|---:|---:|
| Smoke 100 | 162,593 | −0,500 | −0,500 | −0,500 |
| Offpeak 500 | 179,520 | −0,224 | +0,088 | +0,088 |
| Morning 1.000 | 178,910 | −0,335 | +0,038 | +0,038 |
| Afternoon 2.500 | 282,933 | +24,214 (+8,56%) | +21,064 (+7,44%) | +21,064 (+7,44%) |
| Dense 1.000 | 193,171 | −1,660 | −1,629 | −1,629 |

Cả năm cặp giữ cùng số xe đến đích. S0 dense có 2 teleports, các chính sách thích ứng trong cặp này là 0. Không có xe liên quan va chạm ở cả 25 run. Cặp chiều 2.500 cho thấy chi phí toàn mạng tăng trong khi một số hướng giảm P95 wait tại site. Tốc độ mạng chiều S0 8,530 m/s, actuated 7,751 m/s, pressure/forecast-on 7,833 m/s. Kiểm tra theo chuyến hoàn thành cũng cho cùng chiều đánh đổi.

Trung bình theo 5 case của delta cận dưới toàn cohort là +4,299 s actuated và +3,812 s pressure/forecast-on, phụ thuộc mạnh cặp chiều 2.500. Một seed mỗi case với tải/profile chồng nhau chỉ cho phân tích mô tả. CSV chi tiết lưu median, P95, waiting, total time loss, queue, throughput, speed, complete/incomplete, undeparted, teleport, collision và kiểm an toàn.
