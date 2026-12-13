# Đề xuất Phase 03C · chờ phê duyệt

1. **Nguồn và thiết kế.** Chốt phạm vi với GVHD, tập kiểm tra tách ngày/run và tiêu chí coverage trước phân tích. Con số S0 và mô hình hiện là thực nghiệm mô phỏng nội bộ.
2. **Mở rộng có kiểm soát.** Dựa learning curve Ridge trên validation chưa bão hòa, ưu tiên tăng ít run có mục tiêu, nhất là test tải cao và độ phủ cạnh trọng tâm. Định trước seed, cổng, trần tài nguyên và nhóm OOD. Giữ các lượt bị loại.
3. **Thử mô hình nâng cao nhỏ.** ARIMA theo cạnh có phủ tốt, LSTM CPU hoặc một mạng con STGCN khi đủ dữ liệu và phê duyệt. Dùng cùng key, horizon và target hợp lệ. Kiểm ablation graph, missing mask và số lượng run. Không suy ra hiệu quả từ RMSE tổng hợp đơn độc.
4. **Handoff inference.** Giữ HistGB là ứng viên hiệu năng dựa validation, Random Forest là đối chứng MAE, Persistence làm fallback. Khi có API Phase 04, xác nhận schema, thời gian đóng interval, version model và kiểm soát artifact tin cậy. Đo latency ngoài pipeline trước khi đặt SLA.
5. **Báo cáo.** Ghi hiệu quả theo load/nhóm/trục, mức phủ, cluster bootstrap hoặc phương pháp theo thiết kế với đủ run/ngày. Đánh giá sai số dự báo độc lập với giảm ùn tắc. Không triển khai S1/S2/S3 chỉ dựa trên Phase 03A–03B.
