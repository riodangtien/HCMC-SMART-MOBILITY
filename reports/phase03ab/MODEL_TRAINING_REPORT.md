# Huấn luyện baseline CPU

**Dataset `traffic03ab-70f0482e7a67fb8f` · Model version `phase03ab-cpu-v1` · Python 3.12.15 · scikit-learn 1.10.0 · training seed 381 · commit `35aefe8`.**

| Model | Phương pháp đã khóa trước test |
|---|---|
| Persistence | Giá trị tốc độ của interval đầy đủ gần nhất tại đúng t |
| Historical Median | Train median của nhãn theo edge và khung giả lập 15 phút. Nếu thiếu, median cạnh rồi median chung train. |
| Ridge | Imputer median kèm mask thiếu, standard scaler fit train, alpha 10 |
| Random Forest | 28 cây, depth 12, min leaf 20, max features 0,65, tối đa hai worker |
| HistGradientBoosting | Max iter 90, 24 leaves, min leaf 40, L2 0,15, learning rate 0,08, early stopping tắt |

Direct model cho từng horizon. Feature table fit 135.200 cặp ở 5 phút, 108.392 ở 15 phút. Mọi mô hình được thử ở cùng horizon và cohort, giữ tốc độ dự báo không âm. Metadata mỗi artifact chứa schema, dataset/graph hash, git commit, hyperparameters, wall/RSS, latency, đánh giá validation/test và checksum. Học máy chạy CPU, không cài phụ thuộc mới. Lưu 10 model `joblib`, nạp lại kiểm thử prediction, chỉ nạp artifact tin cậy tại máy cục bộ đúng phiên bản. [scikit-learn model persistence](https://scikit-learn.org/stable/model_persistence).

Learning curve Ridge theo 2/4/8 run train, trên validation cố định. MAE 5 phút 6,953 → 5,260 → 4,287 km/h; 15 phút 9,143 → 6,160 → 5,092 km/h. Khi thêm run cũng đổi độ đa dạng profile/load, nên chưa tách riêng hiệu ứng số lượng. Chưa thấy đủ bằng chứng đường cong đã bão hòa. Ưu tiên run test tải cao và ngày được cấp phép trước khi cân nhắc mô hình lớn.
