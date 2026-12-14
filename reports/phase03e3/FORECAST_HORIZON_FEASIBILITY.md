# Feasibility H30/H60 và protocol routing H15

Kiểm 888.110 dòng lịch sử bằng join chính xác cùng edge/run tại phút đóng t+h, có speed hiện thời. Giữ thêm chỉ tiêu đủ ba lag nhân quả. `horizon-by-run.csv` và `horizon-by-split.csv` có số origin, matched, coverage và số run.

| Horizon | Train | Validation | Test lịch sử |
|---|---|---|---|
| H30 | 179.056/512.884 (34,91%), 18/18 run | 64.458/194.091 (33,21%), 7/7 | 72.557/180.949 (40,10%), 5/5 |
| H60 | 12.595/512.884 (2,46%), 13/18 run | 3.573/194.091 (1,84%), 5/7 | 5.759/180.949 (3,18%), 4/5 |

Train có đủ ba lag cho 109.154 và 4.654 nhãn tương ứng. H30 cần run dài hơn và coverage đều theo demand, V2/fixture, edge support, profile thời gian và loại xe. Một cặp cần span tối thiểu khoảng 34/64 phút tương ứng H30/H60 với history. Kiểm nhãn lịch sử mất khoảng 2 giây, RSS cuối 489 MiB; chưa đo chi phí huấn luyện hoặc mô phỏng run mở rộng. H60 BLOCKED cho mô hình so sánh. Kiểm thêm warmup, cửa sổ sau cao điểm, cold edges và mẫu thiếu. Thiết kế mới phải tách run theo seed, lưu denominator và báo cáo lỗi có trọng số/không trọng số với persistence, historical median và HistGB. Không mở holdout đã khóa để chọn mô hình.

## Protocol dự kiến cho H15

Trong 03G, đăng ký trước seed mới không trùng 03E.1/861xx, khóa demand, OD, can thiệp, công cụ và commit. Tối thiểu ba seed mới mỗi profile tải/mạng ở lần kiểm kỹ thuật. Tăng theo phân tích power trước khi đánh giá tác động. Ghép đôi R2 và R3-H15 cùng seed/OD, báo thêm comparator không định tuyến. Dùng nhãn tốc độ cùng edge tại phút đóng t+900. Giữ rule/threshold 03E.1, model H15 pinned, closed-minute, TTL, source age, coverage và hysteresis; log fallback route baseline khi forecast thiếu, cũ, mất support hoặc không có đường hợp lệ.

Lưu seed, travel/person delay theo quy tắc occupancy riêng, tác động nhánh/tab fairness, reroute, coverage, abstain, MAE/bias theo profile và tail. Đăng ký trước giới hạn non-inferiority cho nhóm bất lợi, stop theo an toàn và kiểm vi phạm data contract. Phân tích all scheduled theo cặp, kể cả fallback và run thiếu. Chỉ kích hoạt gate sau phê duyệt và holdout nội bộ. Mốc 03E.3 chưa chạy routing pilot H15.
