# Benchmark Phase 04

Windows i5-12400F, RAM khoảng 15,86 GiB, RTX 3050 6 GiB. Python 3.12.15, SQLite 3.53.1, SUMO 1.29.0, forecast CPU. Một server, một SUMO worker, một subscriber đo. Startup từ spawn đến health READY trong ca recovery **2.09 s**.

| Lượt | Lõi 03G (s) | Worker Phase 04 (s) | Tới bước đầu (s) | Từ WS connect đến terminal (s) | Event/s | Tuổi event p95 (ms) |
|---|---:|---:|---:|---:|---:|---:|
| s0-v2 | 7.54 | 8.42 | 1.71 | 15.26 | 344.4 | 9778.0 |
| s1-v2 | 7.94 | 10.54 | 2.13 | 12.61 | 410.2 | 159.5 |
| s2-routing | 17.02 | 20.01 | 2.21 | 22.04 | 370.8 | 151.3 |
| s2-departure | 15.62 | 19.00 | 9.74 | 21.16 | 358.2 | 157.8 |
| s3 | 7.42 | 9.22 | 0.67 | 11.16 | 99.3 | 166.1 |
| s3-stream-off | 7.42 | 7.87 | 0.64 | 9.95 | 7.7 | 153.0 |
| s3-off | 7.64 | 8.37 | 0.65 | 10.14 | 108.7 | 140.6 |

- HTTP `/health/ready`: 86.5 ms median, 86.5 ms p95, n=1. Forecast `/v1/forecast`: 72.3 ms median, 140.5 ms p95, n=2 gồm request available và stale. Routing `/v1/routing`: 576.5 ms median, 576.5 ms p95, n=1. Departure `/v1/departures`: 7.1 ms median, 333.2 ms p95, n=3.
- 20 yêu cầu catalog, 4 thread client: p50 55.4 ms, max 60.1 ms.
- Replay HTTP median 51.0 ms, p95 64.8 ms, n=11, có verify file trước đọc. Cancel tới terminal 0.50 s.
- Peak RSS sampled toàn cây backend + workers + SUMO 668.1 MiB, CPU của riêng tiến trình backend 16.61 s trên batch, DB main file 65536 B (WAL tách riêng), artifact lớn nhất 17.56 MiB trước nén.
- S0 cố ý cắt và nối lại WebSocket. Tuổi message đo cả thời gian chờ đóng socket cũ và backlog. Chuỗi không mất sự kiện, nhưng lấy catch-up làm độ trễ live sẽ gây hiểu sai.

Các lượt 03G là baseline lịch sử cùng scenario/seed/tải khi tương thích và đọc từ manifests đã kiểm. Điều kiện cache, ghi JSONL, hash hoặc client tăng overhead, không suy công suất đồng thời cao. Native và product timing khác phạm vi. Candidate SLO để đăng ký trước lần đo khác là startup <10 s, quan sát event p95 <300 ms cho một subscriber không reconnect, cancel <3 s từ request được nhận, tuyệt đối không thay đổi bốn file parity. SLO cần test tải riêng, đặc biệt lag khi reconnect.<br>
**Nguồn:** `work/pilot-final/results.json`, `work/recovery-final/recovery-results.json` và các unified manifests.
