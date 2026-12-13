# Kết quả pilot định tuyến

40/40 lượt độc lập, 20 fixture và 20 Văn Thánh V2, hoàn tất tác vụ mô phỏng. Tám bộ nhu cầu có cùng SHA-256, lớp xe, OD và lịch xuất phát giữa năm arm. Cả hai mạng dùng native fixed. Không quan sát thấy collision involvement hoặc teleport trong 40 lượt. Cột chính là hiệu ứng trung bình không trọng số của bốn cặp trên từng mạng, theo giây/chuyến của toàn lịch, bao gồm cận dưới với chuyến censored.

| Cặp đối chiếu | Fixture tổng hợp | Văn Thánh V2 provisional |
|---|---:|---:|
| R1 − R0 | 0,000 s | −1,335 s |
| R2 (75%, 50%) − R1 | −104,438 s | 0,000 s |
| R3 (75%, 50%) − R2 (75%, 50%) | 0,000 s | +0,127 s |
| R2 (100%, 100%) − R2 (75%, 50%) | −129,008 s | 0,000 s |

- Ở fixture, tỷ lệ hoàn thành thấp nhất của R1 là 60,83%, R2 (75%, 50%) là 78,06%, R2 (100%, 100%) đạt 100%. Các trung bình có cutoff không tương đương thời gian cuối cùng của những chuyến chưa đến. R2 (75%, 50%) áp 222 lần đổi tuyến. R3 quay về cùng R2 trên fixture.
- Văn Thánh V2 hoàn thành tất cả chuyến ở các tải pilot. R2 không áp thay tuyến adaptive trong các cohort mô phỏng đã chọn. R3 áp 5 lần ở 11 offer. Cặp R3 − R2 dao động từ −0,042 đến +0,550 s, không cho thấy lợi ích nhất quán.
- Dữ liệu trong `work/evaluation/run-kpis.csv`, `paired-deltas.csv`, và hình `routing-paired-effects.png`. Không suy luận nhân quả ngoài cấu hình mô phỏng đã đăng ký từ bốn cặp trên mỗi mạng.
