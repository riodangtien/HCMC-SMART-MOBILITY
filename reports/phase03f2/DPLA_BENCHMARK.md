# Tài nguyên đo tại máy

CPU Intel Core i5-12400F 6C/12T, RAM hệ thống nhận 17.026.105.344 byte và RTX 3050 6.144 MiB. GPU không dùng. SUMO 1.29.0, Python 3.12 runtime hiện có. Đo cục bộ 15 lượt primary, mỗi run 2.200 step.

| Phép đo | Dải / trung bình |
|---|---|
| Wall SUMO adapter | 6,95–8,22 s, trung bình 7,44 s |
| RSS lấy mẫu Python + SUMO | 226,9–236,7 MB |
| P95 độ trễ một step gồm IO, tín hiệu và DPLA | 3,83–5,31 ms |
| Bằng chứng thô mỗi lượt primary | Xấp xỉ 9,58–10,39 MB, trước nén |

Độ trễ từng Signal Controller được ghi riêng tại `manifest.signals`. Step p95 gồm gọi TraCI, ghi trace và logic lane. Không diễn giải thành SLA điều khiển thật. Giá trị phát triển và lần tái lập có thể thay theo tải máy.
