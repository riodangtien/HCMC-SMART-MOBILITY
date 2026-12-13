# S0 Fixed-time qua pipeline chung

S0 giữ bản mạng, vehicle types, nhu cầu/seed, instrumented SUMO, max cutoff 4.500 s và KPI hiện có. Adapter fixed quan sát, log, lấy mẫu hiệu năng, xác minh program và ghi actual timeline với 0 lệnh sửa thời lượng. Native program có chu kỳ 90 s ở nút pilot, hai xanh 39 s và hai vàng 6 s. 51 controller khác giữ chương trình mặc định cho tất cả kịch bản.

S0 giữ hash cấu hình nhu cầu và cohort đầy đủ. Không phân tích hiệu quả chỉ từ chuyến đã hoàn thành. `mean_all_scheduled_system_time_lower_bound_s` có cả xe chưa khởi hành hoặc chưa đến và tính thời gian từ lịch xuất phát đến cutoff cho cohort chưa hoàn tất. [FHWA về pre-timed và actuated](https://highways.fhwa.dot.gov/sites/fhwa.dot.gov/files/2022-06/fhwasa13027.pdf)

Đối chứng smoke seed 7101 chạy thêm S0 legacy không adapter. Hai run trùng 3.696 bước, SHA-256 demand XML, trips Parquet và KPI JSON. Run tham chiếu đạt 100/100 chuyến, mean travel time 162,05 s và mean scheduled-cohort time 162,5928 s.
