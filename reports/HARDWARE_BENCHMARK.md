# Phần cứng trước và sau setup

**13/12/2026 (Asia/Bangkok)** · Intel Core i5-12400F (12 luồng máy thấy), Windows 11 Pro x64, RTX 3050 6.144 MiB và driver 610.88. RAM Windows nhìn thấy `17026105344` byte (15.86 GiB).

| Phép đo | Trước setup | Sau cài và chạy nghiệm thu |
|---|---:|---:|
| Ổ C trống | 47.72 GiB (51.237.257.216 byte) | 46.64 GiB (50.076.934.144 byte) |
| RAM khả dụng tại điểm đo | 4.85 GiB (5.208.895.488 byte) | 4.44 GiB (4.764.901.376 byte) |
| VRAM khả dụng | 4.503 MiB | 4.261 MiB |

Dùng `System.IO.DriveInfo`, `node:os` và `nvidia-smi`. Đĩa trống giảm khoảng 1.08 GiB giữa hai điểm đo. Đây là delta toàn ổ, không quy toàn bộ cho workspace. RAM/VRAM phản ánh trạng thái hệ thống tại hai thời điểm.

| Smoke | Thời gian runner | RSS cây tiến trình SUMO lấy mẫu tối đa | Xe / bước |
|---|---:|---:|---:|
| `phase01-clean-a` | 1,180505 s | 28.30 MiB | 8 / 64 |
| `phase01-clean-b` | 1,178757 s | 28.34 MiB | 8 / 64 |

Thời gian runner gồm version check, dựng mạng, điều phối và xuất KPI. RSS ghi theo bước, có thể bỏ qua đỉnh giữa hai mẫu hoặc đếm bộ nhớ dùng chung. Fixture này dùng CPU. Hiệu năng hành lang thật, GPU training và Unity 3D chưa được đo.
