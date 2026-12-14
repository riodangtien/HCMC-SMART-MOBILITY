# Fairness guard nghiên cứu

Cohort ghép theo seed là đơn vị phân tích. So S3 với S2 chính, S0 và S3-off thứ cấp. Giữ mọi chuyến đã lập lịch, completion/censoring và occupancy coverage cùng person-delay lower bound. Tách xe buýt, cấp cứu, xe máy, ô tô, hướng, lịch cố định/linh hoạt, app/không, phản hồi, priority và unresolved. Nhóm có missing không ngầm gán quyền hay loại khỏi mẫu số.

| Seed | Toàn cohort S3−S2 (person-s) | Không ưu tiên hoặc unresolved (person-s) |
|---|---:|---:|
| 94201 | 0 | 0 |
| 94202 | +4.036 | +1.678 |
| 94203 | −1.910 | +1.121 |

Nhóm không ưu tiên còn tăng trễ ở seed 94203 dù tổng cohort giảm. `fairness-contrasts.csv` đánh dấu adverse dương theo nhóm như giám sát mô tả. Các nhóm có thể đổi thành phần theo quyết định, do đó dữ liệu theo nhóm không phải hiệu ứng cá nhân. Phase sau cần biên non-inferiority được GVHD duyệt trước, estimand theo người đã lập lịch, cluster bootstrap ở mức seed, completion gate và giới hạn cho nhóm nhỏ. Hiện BLOCKED cho khẳng định công bằng hoặc chính sách tự động.
