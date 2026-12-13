# Thẩm định KPI

Công thức, đơn vị, nguồn, tổng hợp, trạng thái thiếu và giới hạn từng KPI được đặc tả trong `research/S0_KPI_METHOD.md`. Lệnh `pytest tests/test_s0_kpi.py` kiểm tra mean/median/P95, BTI, speed theo thời gian xe, mật độ, chờ E2, hàng chờ, qua nút, hoàn thành, không khởi hành, cận dưới, teleport/collision và hai KPI thiếu điều kiện.

Cohort lấy từ toàn bộ demand. Thời gian thành công dùng chuyến hoàn thành, kèm tỷ lệ hoàn thành và trạng thái còn lại. Unit test với ba chuyến giữ một hoàn thành, một chưa đến đích và một chưa khởi hành; tỷ lệ bằng 1/3. Integration cố ý cắt ở 120 s kiểm tra còn chuyến chưa hoàn thành và đủ 100 mục trong cohort. Không ghi số 0 vào thời gian chưa biết.

Ba định dạng CSV/JSON/Parquet được đọc lại và đối chiếu theo cột, giá trị và vị trí null. CSV giữ ID ở dạng text khi đọc lại. Tolerance đọc xuất dùng `atol=1e-8`, `rtol=1e-9`. P95 dùng nội suy tuyến tính. TTI và V/C là **N/A** ở nghiên cứu này, giữ trường null và có test.

Lưu lượng qua nút là proxy từ thuộc tính `left` của cạnh nhập vào, không thay thế công tác đếm theo hướng. Thước chờ ở nút dùng detector E2 và giới hạn theo vùng phủ. Bản đồ quá tải là cờ xem xét với mật độ trung bình ≥20 xe/km và tốc độ dưới 50% giới hạn SUMO, chưa có chuẩn năng lực thực địa.
