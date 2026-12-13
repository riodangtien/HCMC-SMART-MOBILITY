---
name: traffic-ai-forecasting
description: "Xây và đánh giá dự báo tốc độ theo cạnh từ dữ liệu SUMO hoặc quan sát được phê duyệt, với nhãn horizon chính xác và run holdout."
---

Đọc `scripts/audit_forecast_data.py` và `services/ai_engine/dataset.py`. Giữ dữ liệu theo run, edge, thời điểm đóng khoảng. Đánh dấu observed và simulated riêng. Dùng 300/900 s trước, không gán zero cho cạnh vắng, không dùng dữ liệu sau t làm đầu vào. Dùng cold-start median chỉ khi có cohort so sánh chung xác định.

Chạy dataset builder với ledger đã đóng, kiểm tra seed và hash không trùng. Huấn luyện Persistence, Historical Median, Ridge, RF và HGB cùng tập nhãn. Ghi coverage, mẫu số MAPE, sai số theo run và hiệu năng. Chỉ nạp joblib do pipeline nội bộ tạo và checksum đã được xác minh.

Ví dụ: khi t=600, horizon 300, ghép nhãn đúng t=900 của cùng run/edge. Nếu khoảng 900 bị thiếu, bỏ nhãn và ghi coverage. Nghiệm thu: test sửa dữ liệu sau t không đổi feature tại t, run holdout disjoint, artifact nạp lại cho dự báo trong dung sai công bố. Không diễn giải khả năng tổng quát hóa ngoài mô phỏng. [scikit-learn model persistence](https://scikit-learn.org/stable/model_persistence.html).
