# Giao thức pilot ghép cặp

Giao thức đăng ký tại `84e662a`, sửa cutoff chung trước holdout tại `3a95dda`. Seed phát triển 94101, independent 94201–94203. Cùng seed, network, original demand, ID, OD, occupancy/vehicle composition, cutoff và KPI trong mỗi cặp. Speed profile exogenous được chốt trước kiểm; dùng các thời điểm ±5 phút cho chuyến linh hoạt và giữ no-action. Ghi applied route/clock và cohort hash. Hệ thống không thay class vật lý giữa các arm cùng seed.

Đo S3–S2, S3–S0, S3–S3-DPLA-OFF, S3-DPLA-OFF–S2. Khóa arm và cách xử lý censored, dùng all-scheduled với dấu thời gian quan sát. Exact delay delta ở cặp cùng hoàn thành, báo missing denominators. Đơn vị dùng cho suy luận khoa học là seed/run, ba seed chỉ đủ mô tả. Sensitivity độ tải, claim, threshold, V/C, CMS weights và lỗi dùng seed phát triển, không tái chọn primary. Báo ca xấu và arm không kích hoạt.
