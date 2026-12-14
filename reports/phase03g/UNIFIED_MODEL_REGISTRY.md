# Unified Model Registry

Bản máy đọc `work/unified-model-registry.json` chứa 14 mục gồm 9 mô hình hồi quy, 4 registry phân cụm và 1 candidate phân loại. Hồi quy có H5/H15, đơn vị đầu ra m/s và bảng đánh giá lịch sử dùng km/h theo tên trường. ARIMA chỉ có tám edge. Nhãn phân cụm không đi qua cùng endpoint với nhãn tắc nghẽn.

Registry 03C được kiểm tra chữ ký định danh nội dung, phiên bản, graph, metadata dataset và 51 artifact. Các tập train/validation/test của dữ liệu 03C đóng theo run 18/7/5, mỗi tập có hash lineage. Candidate chứa hash artifact, model ID, phiên bản thư viện, feature schema, estimand và khóa lựa chọn validation. Registry phân cụm giữ dataset riêng và SHA từng file. Các biến thể LSTM/STGCN giữ trong danh sách artifact của họ mô hình.

Live chỉ được đọc joblib từ registry 03C đã pin và matching graph. Candidate mới và artifact mô tả được đăng ký để truy xuất nghiên cứu. Chạy lại kiểm tra toàn bộ registry bằng `python -m scripts.analyze_phase03g`.
