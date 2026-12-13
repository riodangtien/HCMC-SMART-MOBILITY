# Đặc tả person-delay

Với xe i và tuyến cố định, `d_i = max(0, t_arrival - t_scheduled - t_free_flow)`. Xe chưa đến dùng thời điểm cutoff thay thời điểm đến để tính cận dưới. Ghi riêng chưa rời điểm xuất phát và đang đi, cùng tỷ lệ hoàn thành. Nếu phân tích thời gian đi thực, dùng arrival − actual departure và báo trễ chèn xe riêng.

Vehicle-delay = Σ d_i, đơn vị veh·s. Person-delay = Σ occupancy_i × d_i, đơn vị person·s. Weighted person-delay = Σ weight_i × occupancy_i × d_i, đơn vị person·s có trọng số. Occupancy thiếu hoặc không hợp lệ làm kết quả tương ứng null, không đồng nhất với 0. TTI, mean và P95 chuyến hoàn thành dùng mẫu hoàn thành và phải đọc kèm censoring. `weighted_delay_s` lịch sử của lần chạy fixture là vehicle-delay có trọng số. `weighted_person_delay_s` là cột mới tính đúng công thức và có bài kiểm thử riêng.

| Nhóm | occupancy tổng hợp | trọng số nhạy cảm |
|---|---:|---:|
| Xe máy | 1,1 | 1 |
| Ô tô | 1,5 | 1 |
| Buýt | 22 | 1,25 |
| Cấp cứu | 2 | 1 |

Thông số do giao thức fixture đặt để kiểm tra phép tính, tương thích cách tiếp cận BC 3.5.1. Các nhóm có kích thước mẫu khác nhau, nhất là xe cấp cứu. Mọi trọng số dùng ở khâu phân tích, không đi vào quyết định tín hiệu hoặc thuộc tính cá nhân.
