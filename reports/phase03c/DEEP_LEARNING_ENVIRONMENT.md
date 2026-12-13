# Môi trường deep learning

| Thành phần | Đo/kiểm tra |
|---|---|
| Python | CPython 3.12.15, Windows x64 |
| SUMO / TraCI | 1.29.0 cả môi trường gốc và môi trường phase riêng |
| PyTorch | 2.9.1+cpu khóa trong group `deep-learning`, index CPU chính thức, marker Windows AMD64 |
| GPU | NVIDIA GeForce RTX 3050, 6144 MiB; driver 610.88; GPU hiện diện; torch.version.cuda=None và torch.cuda.is_available=False trong bản CPU |
| Đĩa & RAM trước | 49.033.986.048 B trống; RAM 17.026.105.344 B, còn 4.510.109.696 B lúc preflight |
| Dung lượng | Wheel torch 105,7 MiB, wheel networkx 2,0 MiB và sympy 6,0 MiB hiển thị trong log. Env có 1.415.090.301 B kích thước logic, có thể chia hardlink từ cache. |
| Smoke | Import; phép tensor và gradient hữu hạn; optimizer step; state_dict save/load, weights_only; train thật chạy CPU |

Môi trường nằm tại `.runtime/phase03c-dl`. Group mặc định `.venv` giữ nguyên dependency hiện có. Dung lượng trống đã đo ở preflight. Dung lượng wheel thực tế ghi trên log tải; ước lượng trước tải không có bản ghi thời điểm riêng. Mức ngân sách dùng để đối chiếu là 0,5 GiB download và 2 GiB cho môi trường; phần trống trên ổ tại phép đo sau là 43.894.382.592 B. CUDA Toolkit, GPU inference và GPU peak VRAM không áp dụng. SHA-256 lockfile `9ac3c2b047a14c0f5a03bf2f10b5503b73678cb956ba3ee43209dcdcf2440536`. Lệnh khóa và sync kiểm tra trong chỉ mục bằng chứng. [PyTorch 2.9.1](https://pytorch.org/get-started/previous-versions/#v291) · [Giấy phép PyTorch](https://github.com/pytorch/pytorch/blob/v2.9.1/LICENSE)
