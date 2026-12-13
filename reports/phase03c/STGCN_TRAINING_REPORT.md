# Huấn luyện STGCN 64 cạnh

Gốc gói 10, 15 hoặc 30 phút, đối chiếu trên gốc chung bắt đầu sau 30 phút, có tốc độ gốc và nhãn đúng phút. Cấu hình chính 15 phút, mean imputation theo train, mask và graph in/out/spatial. Seed 381. Một mục đích tách tác dụng quan hệ đồ thị khỏi temporal convolution, dùng cùng trần 9 epoch và cùng cách early stop. Cấu hình chính chọn checkpoint epoch 7, L1 validation chuẩn hóa 0,29871.

Cùng seed dự đoán validation lặp khớp, max diff 0 m/s. Seed 382 có MAE validation H5/H15 4,805/4,975 km/h so với 4,695/4,885 của seed 381 trên khóa ablation. Holdout H5/H15 MAE 4,833/4,826 km/h trên khóa chung tám mô hình. Tuy nhiên temporal-only validation tương đương, 4,687/4,887 km/h. So sánh tập khóa chung hỗ trợ ưu thế của họ mô hình ở một số điểm đo, chưa cô lập được lợi ích của graph trên toàn mạng.

Fit CPU 2,813 s, inference median 2,609 ms trên batch 16 phút × 64 cạnh, 61.163 B checkpoint gồm buffers graph, RSS tiến trình 1.067.130.880 B. [Kiến trúc](STGCN_ARCHITECTURE.md) · [Ablation](ABLATION_STUDY_REPORT.md)
