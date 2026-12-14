# Demo kỹ thuật và tái lập

`run_phase03e3 fit` chọn A/B/C, variant, thuật toán, k và seed. Artistic artifacts và chỉ số sinh từ mẫu, không hardcode. Demo chạy mới A/Ward k=5 seed 87219, evaluation 720, Silhouette 0,542. Tham số demo do nhóm chọn để biểu diễn thao tác và được lưu riêng. Chỉ số nghiệm thu dùng fit đăng ký trước, không chọn lại theo demo. `replay` đọc model A chính đã ghi và khớp 720 assignment; `compare` kiểm checksum rồi hiển thị registry/metrics/profile. `check_phase03e3` chạy rebuild mới, so hash và gán qua JSON. Theo dõi trong `work/demo-*.log` và `work/reproduction.log`.

Dashboard chỉ xuất layer kỹ thuật allowlist. Citizen fixture cho phép giữ giờ gốc và ghi trạng thái thiếu thông tin. Chưa có giao diện triển khai. [Hướng dẫn chạy](REPRODUCE.md)
