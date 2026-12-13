---
name: spatio-temporal-graph-learning
description: "Thiết kế, huấn luyện và đánh giá mô hình graph learning nhân quả trên cạnh đường SUMO, với adjacency có hướng, missing mask, dự báo nhiều horizon và ablation."
---

# Spatio-temporal graph learning

Đọc `services/ai_engine/advanced_sequence.py`, `advanced_models.py` và `reports/phase03c/STGCN_ARCHITECTURE.md`. Dùng skill dự báo giao thông cho quy tắc cohort, phiên bản và artifact.

1. Chọn mỗi cạnh có hướng làm một thực thể. Tạo subgraph 50–100 cạnh liên thông, chỉ dùng quan sát train để chọn. Lưu danh sách edge ID đúng thứ tự, network hash, mapping hash, số quan hệ và toán tử.
2. Tạo toán tử predecessor, successor, spatial với self-loop và chuẩn hóa. Kiểm hai chiều không bị đảo do convention [receiver, sender]. Đối chiếu spatial với hướng đường và lớp cầu vượt.
3. Ghép cửa sổ theo phút đã đóng, một run một cửa sổ. Tách giá trị 0 thật, missing mask, nhãn không có quan sát và giới hạn sớm nhất sau lookback. Chuẩn hóa chỉ trên train.
4. Dùng biến thể nhỏ CPU trước. Giữ chúng ngang ngân sách, đo temporal-only, directed-only, bỏ mask, LOCF, độ dài và số run trên cùng khóa. Chỉ mở holdout với registry validation đã chốt.
5. Lưu loss, seed, checkpoint `weights_only`, benchmark, coverage, và cả kết quả không vượt baseline. Báo tên biến thể thay vì gọi là bản tái hiện khi toán tử khác.

Phép thử `python -B -m pytest tests/test_phase03c.py -k "graph or sequence or checkpoint"` trong runtime deep-learning. Mở rộng số cạnh khi có đo RAM, wall và coverage. Nếu quan hệ graph yếu hơn temporal-only, giữ nguyên kết quả và kiểm độ nhạy theo seed trước khi nâng thành engine mặc định.

[STGCN ở IJCAI](https://ijcai.org/Proceedings/2018/505) · [DCRNN ở ICLR](https://openreview.net/forum?id=SJiHXGWAZ) · [PyTorch reproducibility](https://docs.pytorch.org/docs/2.9/notes/randomness.html)
