# Hiệu năng Phase 03G

Máy kiểm thử i5-12400F (6 lõi/12 luồng), RAM khả dụng theo tổng hệ thống khoảng 15,86 GiB, RTX 3050 6 GiB. Python 3.12.15, SUMO 1.29.0. CPU inference, hai luồng BLAS được giới hạn trong các lệnh đo. Không đo tải GPU từ ứng dụng này.

| Phép đo | Bằng chứng |
|---|---|
| Startup | Thời gian đến bước xác nhận đầu khoảng 0,62–9,66 s, gồm chuẩn bị nhu cầu và kế hoạch D3 khi bật. |
| Forecast load và classify | Nạp registry HistGB H5/H15 khoảng 0,025 s trong một lượt; 20.000 rule calls trung bình khoảng 1,02 µs/call. Candidate HistGB fit + validation khoảng 3,46 s. Suy luận candidate p95 5,25 ms/batch 512 dòng, 41 lần sau warmup, không gồm đọc Parquet. |
| Forecast / routing latency | P95 ghi theo lượt trong `h15/full-cohort.csv`, có bước compute và chi phí truy vấn riêng. |
| Departure | D3 tích hợp p95 tối ưu khoảng 549 ms/trip. |
| CMS | Đo lịch sử 03F.1 trên 480 chuyến, khoảng 36.634 quyết định/s, p95 0,045 ms; không gồm SUMO. |
| DPLA | Fixture S3 p95 khoảng 3,88 ms/step bao gồm step TraCI, cập nhật signal và gate. |
| Runtime | Fixture hoàn tất khoảng 7,4–8,1 s, V2 khoảng 7,5–17,0 s. |
| RAM và CPU | Python RSS sampled tối đa khoảng 413 MB trong batch; gần 18,14 CPU-s Python cho route H15. SUMO RSS V2 và combined fixture ghi riêng ở raw manifests. |
| Artifact | Run hoàn tất khoảng 8,5–12,6 MB trước nén; fixture S3 ~10,4 MB. |
| Verify + replay | Khoảng 14–21 ms từ mở path, kiểm hash toàn bộ file đến projection năm bản ghi trên các ví dụ đã chạy. |

Các phép đo wall clock dễ phụ thuộc cache và đồng tải pytest. Để lên ngân sách full-stack, bắt đầu một SUMO job và một client, sau đó đo thêm FastAPI, Dashboard và Unity lần lượt. Dùng JSONL cursor/aggregation và giới hạn snapshot trước khi thử nhiều client. `work/integration/results.json`, `work/microbenchmarks.json`, `work/classification/validation-lock.json` có số gốc.
