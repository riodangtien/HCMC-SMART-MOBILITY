# Benchmark CMS CPU

Windows 11 build 26300, Python 3.12.15, Intel Core i5-12400F 6C/12T, RAM nhận 17.026.105.344 byte, RTX 3050 6.144 MiB xác nhận bởi nvidia-smi. Benchmark chỉ chạy CPU. 480 ca, p50 0,0255 ms, p95 0,0452 ms, batch 0,0131 giây, khoảng 36.634 lượt/giây. RSS sampled peak 185,0 MB, interpreter và thư viện chiếm phần lớn. Serialize 0,0212 s cho 1.108.887 byte, replay checksum 0,0118 s. Số đo cục bộ, không tính network/API và không suy SLA. Xem `work/benchmark.json`.
