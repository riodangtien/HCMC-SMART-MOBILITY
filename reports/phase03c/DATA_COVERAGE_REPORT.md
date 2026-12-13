# Chất lượng và độ phủ theo run

| Cohort holdout | H5 có nhãn và dự báo | H15 có nhãn và dự báo |
|---|---:|---:|
| Toàn mạng, năm baseline | 143.543 / 576.774 · 24,89% | 116.914 / 479.674 · 24,37% |
| 64 cạnh, đủ tốc độ gốc/đích | 9.717 / 19.008 · 51,12% | 7.943 / 15.808 · 50,25% |
| 64 cạnh, tám mô hình chung khóa | 4.555 / 19.008 · 23,96% | 3.074 / 15.808 · 19,45% |

Mẫu số là số cạnh × số gốc phút còn horizon trước khi kết thúc từng run. Bảng lưu độ phủ từng run. Hiện không có dòng cho các cạnh-phút không hoạt động; thiếu quan sát và tốc độ 0 là hai trường hợp riêng. Loại cửa sổ cuối chưa đóng và nhãn sau cutoff. Hiệu chỉnh khi nguồn tín hiệu không có quan sát dùng null.

J1–J7 được xác định bằng cạnh có hình học trong 120 m từ node OSM đã đăng ký, đo EPSG:32648. Cạnh có thể thuộc nhiều vùng nên tổng các nhóm không dùng làm số mẫu toàn mạng. `focus-metrics.csv` giữ cả vùng có n = 0. `run-data-quality.csv`, `edge-coverage.csv` và `model-coverage-counts.csv` cho phép truy nguyên các mẫu số. Bản đồ dùng dữ liệu thực nghiệm được mô phỏng.

Cả hai run chiều 5.000 bổ sung ở train và cả hai run sáng 5.000 ở holdout gốc bị loại. Hai run đủ điều kiện ở tải 5.000 trong final holdout đều là offpeak. Các lỗi do congestion/teleport có thể làm cohort nghiêng về luồng giao thông dễ chạy hơn. [Holdout](FINAL_HOLDOUT_REPORT.md) · [Bằng chứng](EVIDENCE_INDEX.md)
