# B · Nút Văn Thánh V2, phân cụm proxy

Nút đo từ registry 52 nút SUMO. Hai run train giữ 28 nút qua điều kiện ≥3 bin. Tập evaluation gồm 28 profile, dashboard gắn cụm 25, đánh dấu 3 thiếu coverage evaluation và 24 thiếu coverage train. Các ID này xác định hình học hạ tầng mô phỏng.

K-means k=3 trên proxy một giờ, kích thước 3, 7 và 18. Silhouette 0,226, DB 1,231, CH 10,25. ARI với Ward 0,399, ARI sau robust scaling 0,084, bootstrap thấp nhất 0,325. Tỷ lệ ô thiếu evaluation 6,12%, cờ ngoại lệ 39,29% số profile. Khi trình bày, giữ nhãn provisional và hiển thị coverage.

Đại diện gần tâm nhất trong các nút đủ coverage của cụm 0, 1, 2 lần lượt là `14100393488`, `13495085545` và `13441692401`. Trình tự được suy trực tiếp từ model, không đánh giá mức độ nguy hiểm hoặc mức ưu tiên.

**AIM-13 BLOCKED.** Chuỗi 24 giờ và công suất theo hướng/điều kiện chưa có. Flow theo giờ và queue phụ trợ chưa tạo được tỷ lệ V/C. Để mở gate cần 24 bin giờ đầy đủ, công suất có đo lường/nguồn cùng đơn vị theo hướng và cấu hình tín hiệu, quy tắc quality control, đối chiếu vòng 24 giờ và holdout mới. Cluster proxy không đủ để đặt ưu tiên tín hiệu. Bằng chứng `work/datasets/B-long-panel.csv` và `work/models/B-shape`.
