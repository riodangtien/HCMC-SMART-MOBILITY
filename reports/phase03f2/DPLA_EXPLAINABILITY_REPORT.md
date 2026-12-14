# Quyết định có thể truy nguyên

Decision trace mỗi step có decision_id, clock, lane, policy/CMS version, network version/hash, actual SUMO observations, evaluation snapshot, proposed/previous/actual state, trigger, gate verdict, các class sau readback, warning, abort reason và reason_vi. Giữ source V/C là lịch demand tổng hợp. Flow theo schema trace v1 là tuple có thứ tự vehicles, people, priority_people, unresolved_people, unknown_occupancy_vehicles, current_vc, priority_ratio. Bộ đọc sử dụng cùng định nghĩa với runtime.

Lý do văn bản theo mã, ví dụ còn xe trên lane/via, trễ observation, không đủ numerator, signal chưa đỏ và đang chờ recovery. Ghi mã lý do thay vì suy từ màu hoặc nhãn. Dashboard aggregate có event history và KPI so cặp, Citizen chỉ có lane status cảnh báo, Unity replay lấy từ SUMO.
