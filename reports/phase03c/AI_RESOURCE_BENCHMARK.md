# Benchmark AI cục bộ

Windows x64, PyTorch CPU, thread count 2. RTX 3050 6 GiB, driver 610.88 kiểm bằng nvidia-smi. Máy được nhận diện Intel Core i5-12400F và 12 logical threads trong kiểm tra Phase 01; truy vấn CIM tại Phase 03C bị môi trường hạn chế. CPU chạy mô phỏng và bench trong Phase 03C. Peak VRAM N/A vì GPU không huấn luyện.

| Model chính | Fit tường đồng hồ | Inference median | Artifact | RSS lấy mẫu xấp xỉ |
|---|---:|---:|---:|---:|
| HistGB H5/H15 | 2,147 / 1,729 s | 1,822 / 1,603 ms | 125.493 / 126.415 B | 1,30 / 1,23 GiB |
| RF H5/H15 | 28,727 / 21,660 s | 14,415 / 13,674 ms | 1.875.896 / 1.750.957 B | 1,19 / 1,16 GiB |
| ARIMA | 0,019 s | 2,446 ms | 8.619 B | 1,01 GiB |
| LSTM | 5,911 s | 1,243 ms | 8.945 B | 1,12 GiB |
| STGCN | 2,813 s | 2,609 ms | 61.163 B | 0,99 GiB |

Median của ba lần dự báo trên batch (512 hàng cho mỗi horizon tabular, 16 phút × 64 cạnh và hai horizon cho sequence). Giá trị loại thời gian đọc và bước tạo feature online. RSS lấy mẫu khoảng 40 ms của tiến trình, gồm dataset/runtime đã nạp và có thể bỏ lỡ đỉnh ngắn; benchmark model trong cùng một tiến trình. Thời gian phụ thuộc tải máy. Giữ định dạng và đơn vị để không so trực tiếp hai kích thước workload. [Bằng chứng](EVIDENCE_INDEX.md)
