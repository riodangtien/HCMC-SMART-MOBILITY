# Độ ổn định khi thay đổi quy trình

| Tập | ARI median bootstrap toàn run | Tín hiệu nhạy |
|---|---:|---|
| A | ~1,000 | Bỏ khoảng cách, ARI 0,537. Robust scaling 0,837. |
| B | 0,936 | Bootstrap có lần 0,325. Robust scaling 0,084. |
| C shape | 0,904 | Bootstrap thấp nhất khoảng 0,808. Khác phân hoạch magnitude. |
| C magnitude | 1,000 | Nhóm nhỏ 10 thực thể, cần thêm stress-test mật độ và ngày. |

So các phân hoạch bằng ARI trên cùng evaluation, có NMI theo kết quả cặp chính. Seed, block bootstrap, Gaussian perturbation, chuẩn hóa robust và feature ablation trong `work/models/*/stability.csv`. Thử bootstrap chỉ hai run train, nhiều lần resample có cùng blocks và chưa đủ để tính khoảng tin cậy đại diện. Không gộp các dòng cùng run thành những quan sát độc lập. B giữ mức exploratory ngay cả khi median cao.
