# S2 theo phạm vi đã kiểm chứng

| Phạm vi | Trạng thái | Bằng chứng |
|---|---|---|
| Native-fixed trên fixture và V2 | PASS kỹ thuật giới hạn | 16/16 arm D0–D3. Điểm đổi giờ có hiệu ứng trong fixture, V2 không tìm đủ bằng chứng đổi giờ. |
| S1 một nút Văn Thánh V2 | PASS tích hợp kỹ thuật, PROVISIONAL | 2146838337, một cặp D0/D3 cùng seed. Đổi giờ 0, đổi tuyến 1 ở D3; chi phí +0,376 s/chuyến so D0, 0 vi phạm. Bộ điều khiển khác giữ native. |
| S1 một nút fixture | PASS trên fixture riêng | Site short đủ điều kiện qua audit detector, native timings và Safety Gate. D3 đổi giờ 35, đổi tuyến 85, generalized time 140,21 so với 220,36 s/chuyến ở D0. Hai run không vi phạm trace. Không gộp vào pilot primary. |
| D4 forecast-assisted joint | BLOCKED | Không có pre-trip HistGB causal phủ khung +/−30 phút. |
| S2 đầy đủ và toàn hành lang Văn Thánh | BLOCKED | S1 đa nút Văn Thánh thiếu đủ hiện trường và site đủ điều kiện. Chưa có đánh giá field hoặc suy rộng. |

Định nghĩa gốc S0 baseline, S1 có điều khiển thích ứng, S2 thêm điều hướng và giờ xuất phát, S3 thêm CMS/DPLA. Catalog v4 giữ kịch bản gốc và ID pilot riêng. Các kết quả kỹ thuật không đóng S2 đầy đủ.
