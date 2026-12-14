# Khả thi H30 và H60

Đếm nhãn tốc độ đúng t+h, cùng run và edge trong 888.110 origin. Ngưỡng đăng ký tối thiểu 50% có cặp ở mỗi split. Các tỷ lệ dưới đây theo train / validation / test.

| Horizon | Train | Validation | Test | Kết luận |
|---|---:|---:|---:|---|
| H5 | 74,15% | 73,54% | 79,33% | Giữ model đã pin |
| H15 | 59,26% | 58,01% | 64,61% | Giữ model đã pin |
| H30 | 34,91% | 33,21% | 40,10% | BLOCKED |
| H60 | 2,46% | 1,84% | 3,18% | BLOCKED |

H30 còn 179.056 nhãn train, tập trung về origin sớm hoặc đợt nhu cầu dài. H60 có target trong 13/18 run train, 5/7 validation, 4/5 test. Bảng `work/horizons` ghi mẫu số, có đủ ba lag và coverage từng run. Tăng thời lượng quan sát và đủ chế độ tải trước khi đăng ký lại, khóa nhóm holdout mới theo run/seed rồi so baseline trên common support.
