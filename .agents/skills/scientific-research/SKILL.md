---
name: scientific-research
description: "Thiết kế câu hỏi, giả thuyết, nhóm đối chứng và giao thức thống kê cho mô phỏng hoặc đánh giá UX."
---

# Mục đích và kiến thức

Đơn vị phân tích mô phỏng là run/seed; UX là người tham gia hoặc cặp nhiệm vụ. Tách ý định, hành vi và dữ liệu mô phỏng.

## Quy trình

Lập bảng biến–đơn vị–giả thuyết–kết quả. Khóa cohort, seed, cách xử lý thiếu dữ liệu và điều kiện loại trước khi xem hiệu quả. Chọn ghép cặp, kiểm tra giả định và ghi CI. Kiểm định không thua kém cần biên đã duyệt.

**Công cụ** dùng Python thống kê, manifest run, docs/EXPERIMENT_PROTOCOL.md và RESEARCH_HYPOTHESES.md.

## Nghiệm thu

Thiết kế ghi trước có giả định, phép đo, nhóm đối chứng, tiêu chí và giới hạn.

Lỗi thường gặp: Xem các xe cùng run như mẫu độc lập hoặc suy ra không tác hại từ p > 0,05.

An toàn: Chỉ dùng dữ liệu có nguồn và quyền. Việc tuyển/thu dữ liệu thật cần phê duyệt nghiên cứu.

## Ví dụ và phép thử sử dụng

So sánh S0/S3 bằng cùng seed và demand; giữ mọi cặp thất bại trong nhật ký.

Lấy hai scenario từ scenarios.json, trình bày bảng ghép run và điều kiện loại khi một cặp lỗi.

Tài liệu chính thức: [SciPy stats](https://docs.scipy.org/doc/scipy/reference/stats.html).

So sánh S1 ghép cùng demand/cutoff và giữ phiếu cược xấu. Theo dõi cả thời gian toàn scheduled cohort lẫn P95 theo hướng. Forecast-off phải cùng policy/weights; đối chiếu thêm actual timeline để tách chất lượng dự báo khỏi tác động điều khiển. [Pilot](../../../reports/phase03d/CLOSED_LOOP_EXPERIMENT_REPORT.md)
