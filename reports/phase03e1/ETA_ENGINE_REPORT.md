# ETA và sai số

ETA ban đầu tính trên tuyến còn lại tại lần đầu có cạnh/làn truy xuất hợp lệ sau khi chèn xe. ETA update là dự báo tại thời điểm xem xét trong hành trình; số giây thực được lấy từ arrival của SUMO. Sai số có dấu bằng estimated arrival trừ actual arrival. Bias âm thể hiện báo sớm. Với chuyến chưa đến, giữ ETA đã phát nếu có và không gán giá trị sai số. Coverage có mẫu số là toàn cohort được lên lịch.

| Phạm vi pilot | ETA ban đầu có giá trị theo lịch | ETA ban đầu có arrival khớp | MAE ban đầu theo run |
|---|---:|---:|---:|
| Fixture | 5.024 / 5.200 | 4.356 / 5.200 | 33,22–238,52 s |
| Văn Thánh V2 | 4.800 / 4.800 | 4.800 / 4.800 | 66,24–73,02 s |

ETA update có 2.556 chuyến được phát ở fixture, ghép chính xác 2.364 arrival. V2 có 2.338 được phát và ghép. Update thường xảy ra gần đích, theo cohort có offer hoặc đang được xem xét, nên sai số nhỏ hơn không đo được ưu thế của model với ETA ban đầu. So thời điểm phát, thời gian còn lại, loại xe, OD và tải trước khi dùng số này để ra quyết định sản phẩm.

`work/evaluation/eta.csv` có MAE, RMSE, median absolute error, P95 absolute error, bias, coverage, completion và chia nhóm theo OD/type/bucket/load/seed. Calibration để null cho đến khi có phương pháp được duyệt và holdout riêng. Không trộn kết quả với khoảng tin cậy của tuyến “ổn định”.
