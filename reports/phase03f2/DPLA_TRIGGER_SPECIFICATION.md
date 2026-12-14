# Quy tắc đề xuất kích hoạt

Trigger thuần nhận snapshot time, geometry, capacity, forecast timestamp, detector, signal state, hazard và person-flow. Đề xuất khi geometry/condition hợp lệ, V/C H15 >0,85 và tỷ lệ người ≥12%. Kiểm biên V/C bằng 0,85 từ chối, tỷ lệ đúng 12% có thể đạt nếu các điều kiện khác thỏa. Dữ liệu stale, forecast/capacity thiếu, ratio chưa biết và detector bị mất có reason code riêng. Tại NORMAL chỉ xét bắt đầu warning theo mốc phút.

Ngưỡng chỉ tạo đề xuất FSM. LaneSafetyGate kiểm thực tế khác tầng Trigger. Đọc lại quyền và theo dõi từng tick. Các trạng thái thông báo có flag chất lượng/đồng hồ, không cấp quyền giao thông thực tế.
