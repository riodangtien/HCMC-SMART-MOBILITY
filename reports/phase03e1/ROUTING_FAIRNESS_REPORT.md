# Fairness, tập trung tuyến và dịch chuyển hàng chờ

Bảng `fairness.csv` tách accepted, declined, no offer, non-participating và từng lớp xe. Person-delay dùng occupancy synthetic đã khóa 1,5 ô tô, 1,1 xe máy, 22 buýt, 2 cấp cứu. Dùng free-flow của tuyến đăng ký làm chuẩn chung và cutoff làm cận dưới cho chuyến chưa đến. `paired-groups.csv` ghép cùng ID, OD, loại và lịch. Các nhóm xác định sau treatment là mô tả, không phải hiệu ứng nhân quả theo nhóm. Mẫu cấp cứu nhỏ.

- Ở fixture với mức p/c=100% so mức 75%/50%, 30 chuyến thuộc nhóm có đổi tuyến vẫn chậm hơn trong cặp. Tại V2, R3 so R2 có 3 chuyến chậm hơn trong 5 chuyến chấp nhận gợi ý; 52 chuyến không tham gia cũng có thời gian cao hơn. Có lợi ích và bất lợi cùng lúc giữa từng chuyến.
- Ở seed 85111, fixture 360, long-out nhận 65 xe dưới R2 (75%, 50%), 198 xe dưới mức 100%. Tổng stopped time tăng từ 52 lên 530 veh·s. Bộ quan trắc cốt lõi lấy cạnh từ demand đã đăng ký nên nhánh thay thế có thể vắng trong bảng queue.
- Chẩn đoán riêng seed 85121, load 360, quan sát cả hai nhánh trước khi gợi ý, long-out lần lượt có 0, 87, 204 lượt vào ở R1, R2 (75%, 50%) và R2 (100%, 100%). Stopped time 0, 111 và 597 veh·s; cực đại đếm dừng tại phút đóng 0, 0 và 5 xe. Short-in giảm từ 20.983,22 xuống 5.784,17 veh·s giữa hai cực. Cận dưới thời gian toàn cohort giảm từ 494,04 xuống 175,84 s. Đây là bằng chứng dịch chuyển hàng chờ trên fixture, không phải bằng chứng nhánh phụ quá tải tại thực địa.

`work/full-edge-diagnostic/branch-queues.csv` giữ cả thời gian quan sát, lượt vào và số phút quan sát. Báo network throughput, waiting, speed, completion, P95 delay và detour đọc từ `work/evaluation/run-kpis.csv` theo network/tải/seed. Không loại lượt bất lợi và không dùng capacity hiện trường chưa kiểm chứng.
