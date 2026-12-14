# Hiệu chuẩn ETA

`eta-by-scope.csv` tách pre-trip từ 03E.2 và điểm pre-trip/in-trip gần cuối chuyến của pilot H15, theo mạng/profile/tải/seed/arm/loại xe. MAE, RMSE, median, p95, bias, số issued, completed và matched có mẫu số riêng. `h15/common-support.csv` phân tích tất cả query dùng forecast trên hỗ trợ chung. Hai bảng khác đơn vị phân tích. Tại seed 95312, sai số query H15 xấp xỉ +76.624 giây vì module đã phát một ước lượng quá lớn. Giữ trong thống kê, cần điều tra kiểm soát chi phí/ETA trước khi hiển thị recommendation rộng hơn.

Ở 03E.2 có 2 seed calibration độc lập mỗi mạng. Split conformal 90% theo block lấy hạng ceil((n+1)*0,9) = 3, vượt n=2. Chín block là điều kiện số học tối thiểu cho hạng hữu hạn, còn cần holdout riêng và giả định tương đồng phù hợp. Pilot H15 là tập đánh giá, không dùng để hiệu chuẩn. Interval, empirical interval coverage và thẻ “Ổn định nhất” hiện null/BLOCKED. Có thể dùng ETA điểm có nguồn, tuổi và phạm vi nghiên cứu. [Split conformal prediction](https://arxiv.org/abs/2107.07511)

Cần đăng ký riêng residual theo block network/profile/seed, đánh giá coverage toàn block và từng nhóm, công bố độ rộng và tỷ lệ thiếu, giữ quantile calibration và holdout bất biến.
