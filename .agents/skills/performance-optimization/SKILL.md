---
name: performance-optimization
description: "Đo wall-time, RAM, output và chất lượng trước khi mở rộng mô phỏng hoặc huấn luyện CPU theo từng run."
---

Lấy mốc RAM/đĩa trước batch, chạy SUMO tuần tự. Giữ cache runtime và log ngoài Git. Dùng Parquet nén, lưu bằng chứng khác biệt, không xóa run. Tách thời gian dựng đặc trưng, fit và predict. Đặt số worker và kích thước batch trước đo. Khối mẫu RAM là xấp xỉ, ghi chu kỳ và tiến trình tại lúc đo.

Ví dụ: 10.000 chuyến vượt cổng hoàn thành/teleport dù máy còn RAM. Không quy lỗi chất lượng mô phỏng cho phần cứng. Thử thay một yếu tố thời gian xả tải và giữ run cũ để đối chứng.

Nghiệm thu: báo cáo cấu hình, phạm vi, số nấc, mức cao nhất đạt, chi phí tính toán và artefact; chạy lại cùng seed có sai số trong dung sai. Không tắt kiểm tra hoặc sửa cấu hình hệ thống để đạt thông số. [SUMO performance guide](https://eclipse.dev/sumo/docs/Simulation/Performance.html). [scikit-learn parallelism](https://scikit-learn.org/stable/computing/parallelism.html).
