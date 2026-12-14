# Unity Mirror, Forecast, What-if

`/v1/twin/mirror` trỏ stream live hoặc trả recorded vehicle frames. Vehicle x/y theo mét SUMO, heading theo độ theo chiều kim đồng hồ từ Bắc, speed m/s, class/lane/edge/graph hash có provenance. Signal và DPLA lấy từ confirmed state. Mã xe thiếu ở native fixture sparse history thì trở về frame rời. Không dựng quỹ đạo từ frame không có ID hay nội suy đèn/FSM.

`/v1/twin/forecast` đọc event forecast nguồn pin, horizon và coverage có scope. Range null nếu chưa hiệu chuẩn. `/v1/twin/what-if` yêu cầu hai run ghi lại cùng network, seed, load và trả KPI theo provenance. Unity sau giữ gốc local, chiếu (X,Y) SUMO sang (x,z) Unity có kiểm cardinal và timestamp. Không có Unity scene trong Phase 04.
