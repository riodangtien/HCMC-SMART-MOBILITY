---
name: traffic-ai-forecasting
description: "Xây và đánh giá dự báo tốc độ theo cạnh từ dữ liệu SUMO hoặc quan sát được phê duyệt, với nhãn horizon chính xác và run holdout."
---

Đọc `scripts/audit_forecast_data.py` và `services/ai_engine/dataset.py`. Giữ dữ liệu theo run, edge, thời điểm đóng khoảng. Đánh dấu observed và simulated riêng. Dùng 300/900 s trước, không gán zero cho cạnh vắng, không dùng dữ liệu sau t làm đầu vào. Dùng cold-start median chỉ khi có cohort so sánh chung xác định.

Chạy dataset builder với ledger đã đóng, kiểm tra seed và hash không trùng. Huấn luyện Persistence, Historical Median, Ridge, RF và HGB cùng tập nhãn. Ghi coverage, mẫu số MAPE, sai số theo run và hiệu năng. Chỉ nạp joblib do pipeline nội bộ tạo và checksum đã được xác minh.

Ví dụ: khi t=600, horizon 300, ghép nhãn đúng t=900 của cùng run/edge. Nếu khoảng 900 bị thiếu, bỏ nhãn và ghi coverage. Nghiệm thu: test sửa dữ liệu sau t không đổi feature tại t, run holdout disjoint, artifact nạp lại cho dự báo trong dung sai công bố. Không diễn giải khả năng tổng quát hóa ngoài mô phỏng. [scikit-learn model persistence](https://scikit-learn.org/stable/model_persistence.html).

## Phase 03C

Chạy V2 với `dataset_v2.py`, dùng `advanced_train.py` để khóa registry train/validation và dùng `advanced_evaluate.py` để mở holdout độc lập. Giữ 12 run train/validation cũ, loại toàn bộ test đã công bố. Audited allowlist không nhận profile, tổng nhu cầu, seed, giờ giả lập mã hóa hoặc nhãn. Dùng LSTM nhỏ CPU, ARIMA và biến thể STGCN phục vụ nghiên cứu, giữ model engine theo validation. Xác minh artifact theo registry được ghim. Dùng [quy trình PyTorch reproducibility](https://docs.pytorch.org/docs/2.9/notes/randomness.html).

Phép thử `python -B -m pytest tests/test_phase03c.py -k "feature or target or inference or version"`; chạy `scripts.verify_phase03c_handoff` trên artifact thực. Báo cả MAE/RMSE/coverage theo cohort và seed.

Trong vòng điều khiển, đánh giá key phút đã đóng và TTL. Pin model registry, đo support S0→S1, log forecast off/on và assert actual signal trajectory. Tham khảo `test_forecast_outlier_and_shift_use_current_feedback_only`.
