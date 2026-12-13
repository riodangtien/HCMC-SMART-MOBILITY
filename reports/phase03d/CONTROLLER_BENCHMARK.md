# Benchmark controller CPU

Máy Intel i5-12400F, RAM 16 GB theo inventory trước, Windows x64, Python 3.12.15, SUMO/TraCI 1.29.0. HistGB CPU với threadpool giới hạn 2, bộ cài GPU không dùng.

| Chỉ tiêu trên 25 run | Đo được |
|---|---:|
| Wall time / run | 6,58–16,12 s |
| Steps / wall second | 266–531 |
| SUMO RSS mẫu đỉnh | 72.675.328–77.721.600 B |
| RSS tiến trình Python/controller mẫu đỉnh | đến 390.340.608 B |
| P95 quyết định fixed/rule theo run | 0,603–0,910 ms |
| P95 quyết định forecast-on theo run | 0,835–8,086 ms |
| Thời gian tích lũy làm việc controller, forecast-on | 0,908–2,002 s/run |
| Snapshot v1 | 516.486–1.102.385 B/run |
| Inference | 208 batch và 416 predictions, chỉ các phút có cạnh quan sát |

RSS là sample, không quy toàn bộ tiến trình Python cho thuật toán. P95 tính trên quyết định mỗi 5 giây và gồm inference nếu trùng với t đóng phút. `run-kpis.csv` giữ từng run, số bước, giới hạn, thời gian và calls. Danh mục benchmark 25 run và replay tách khỏi fixture. GPU/VRAM N/A.
