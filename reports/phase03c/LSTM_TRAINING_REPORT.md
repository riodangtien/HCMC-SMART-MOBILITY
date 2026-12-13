# LSTM

Hochreiter và Schmidhuber (1997), *Long Short-Term Memory*, Neural Computation 9(8), 1735–1780. Impl dùng API hiện đại `torch.nn.LSTM`. [Bài gốc](https://doi.org/10.1162/neco.1997.9.8.1735) · [API PyTorch](https://docs.pytorch.org/docs/2.9/generated/torch.nn.LSTM.html)

Mỗi phút có ba feature động và ba mask trên từng cạnh. Với trạng thái tế bào c_t = f_t ⊙ c_(t−1) + i_t ⊙ g_t và h_t = o_t ⊙ tanh(c_t), head tuyến tính dùng h cuối sinh H5 và H15. Một tầng 16 hidden, dropout 0, batch 16 gốc, Adam 0,004, gradient clipping 1, tối đa 9 epoch, patience 3. L1 mask trên nhãn, chuẩn hóa tốc độ từ train. Chia trọng số giữa các cạnh. Ưu điểm dự báo phi tuyến theo lịch sử, hạn chế là bỏ qua cấu trúc liền kề và độ phủ gốc/nhãn.

Seed 381, cửa sổ 15 phút đạt epoch 3 với validation L1 chuẩn hóa 0,30317. Cửa sổ 10 và 30 phút và seed 382 thử riêng trên validation. Checkpoint weights-only kiểm tra tải lại. Cùng seed lặp validation khớp chính xác trên máy. Trên khóa holdout chung, H5/H15 MAE 4,802/4,922 km/h. Fit 5,911 s CPU; 8.945 B trọng số. [Ablation](ABLATION_STUDY_REPORT.md) · [Tài nguyên](AI_RESOURCE_BENCHMARK.md)
