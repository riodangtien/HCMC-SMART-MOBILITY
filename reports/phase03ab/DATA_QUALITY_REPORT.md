# Chất lượng dữ liệu dự báo

| Kiểm tra nguồn Phase 02 | Kiểm chứng |
|---|---:|
| Bản ghi S0 5.000 | 39.160 |
| Cạnh từng xuất hiện / toàn graph | 841 / 1.942 |
| Mốc kết thúc interval | 71 |
| Trùng edge_id + end_s | 0 |
| Tốc độ null / ngoài biên số | 6 / 0 |
| Tốc độ 0 hợp lệ có exposure | 137 |
| Interval đủ 60 giây | 39.159 hàng |
| Partial 4.200–4.202 s | 1 hàng |
| Mốc đủ 60 giây mất toàn mạng | 0 |
| Full lattice 1.942 × 70 | 135.940 |
| Lattice vắng | 96.781 |
| Hàng full có tốc độ hợp lệ | 39.153 |
| Teleport / chưa hoàn thành | 34 / 0 |

Nguồn đối chứng `phase02-forecast-handoff/edge-features.parquet`; SHA-256 `53a0144296bf58aa7290b2363c1d33a3329d39646149449f546af6b85575e0e8`. Node/edge/adjacency lần lượt 1.016/1.942/2.926; split Phase 02 một run 37/9/9 interval ở horizon 300 s, không dùng như ba run độc lập.

Quy tắc Phase 03: giữ số 0 khi thật sự có mẫu và tốc độ 0, để null với tốc độ vắng/âm/không hữu hạn hoặc lớn hơn 45 m/s hay exposure không dương. Không lấy mẫu partial làm feature hoặc nhãn. Khi edge không có hàng, vá bằng mặt nạ coverage và thống kê mẫu số, không gán tốc độ 0. Duplicate hoặc ID ngoài graph làm pipeline báo lỗi. Tốc độ/lưu lượng/mật độ cao hợp lệ được giữ; không cắt các mẫu bất lợi để giảm sai số. Giới hạn 45 m/s là kiểm tra hợp lệ kỹ thuật, không dùng làm ngưỡng ùn tắc.

Không loại trực tiếp các hàng edge hợp lệ chỉ vì có teleport hoặc xe chưa hoàn thành ở run. Đánh dấu từng run trong manifest và chỉ nhận run thỏa cổng định trước. Run bị cắt nhẹ nhưng được chấp nhận vẫn ghi số xe chưa xong; không suy diễn toàn bộ thời lượng. Sai số dùng cùng các cặp có tốc độ t và nhãn t+h hợp lệ, báo thiếu coverage theo cả bảng có mẫu và lưới đầy đủ.
