# Kiến trúc AI

Luồng đề xuất: chuỗi tốc độ/lưu lượng theo edge → baseline persistence, sau đó mô hình CPU → dự báo 15/30/60 phút → đánh giá độc lập → đề xuất hành động mô phỏng. Chia train/validation/test theo thời gian, xem xét khoảng cách giữa cửa sổ theo horizon. Fit preprocessing trên tập train. Đo MAE/RMSE, quy tắc MAPE gần 0, độ trễ suy luận và chi phí. [KB `7; LR `8](REFERENCES.md). [TimeSeriesSplit](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html).

Dự báo và điều khiển là hai phép kiểm chứng. Đối chiếu rule-only với AI-assisted. Bộ điều khiển công bố quyết định, lý do và trạng thái ràng buộc trong sandbox mô phỏng. DPLA chỉ xét dữ liệu chuyến đi tổng hợp, lập kế hoạch fallback về cấu hình cố định, ghi kết quả theo nhóm. Người dùng chưa duyệt ngưỡng ánh xạ CMS hoặc vận hành thực địa.

Phase 01 chỉ xác minh thư viện CPU và cấu hình kịch bản. Chưa có tập dữ liệu, mô hình được huấn luyện hoặc kết quả H3. PyTorch/GPU hoãn đến khi có workload và baseline cần so sánh.
