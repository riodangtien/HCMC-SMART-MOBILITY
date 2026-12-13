# Kiến trúc Traffic Signal Controller

| Biên | Trách nhiệm |
|---|---|
| Traffic State Observer | Đọc lane/edge subscriptions, E2 và actual program/phase, timestamp, occupancy, halting, waiting, speed, density. Null cho thiếu speed/detector. Đếm thay đổi tập xe vào/ra là proxy, gồm cả chuyển làn. |
| Forecast Adapter | Kiểm hash model/data/graph, tổng hợp đủ 60 step và gọi registry HistGB H5/H15; lọc độ phủ, shift và tuổi snapshot |
| Signal Policy | `propose` tạo target duration xanh giới hạn. Fixed-time không đề xuất ghi. Policy không giữ kết nối TraCI. |
| Safety Gate | `validate` kiểm dữ liệu, trạng thái, min/max, clearance và downstream; trả Approval và lý do |
| Phase Transition Manager | Xác minh từng giây actual TraCI program, lamps, thời điểm đổi pha, SUMO native next và giới hạn đỏ |
| SUMO Controller Adapter | `apply_in_simulation` gọi `setPhaseDuration` trên pha xanh đã qua gate; SUMO sở hữu mọi bước, clearance và thứ tự |
| Decision Logger / Performance Monitor | `log_decision` lưu actual/đề xuất/chấp thuận/kết quả, latency, lý do bị từ chối, status dự báo, RSS lấy mẫu |
| Experiment Runner | Một owner loopback, seed và input hash; tổng hợp cặp và replay có manifest |

Hàng chờ quan sát trong E2 là jam trên vùng thiết kế detector. Lane-halting, lane waiting và occupancy là ground truth ở tầng mô phỏng với cảm biến lý tưởng. Điểm hướng dùng lane/edge, thiếu tỷ lệ rẽ quan sát thì dùng proxy có ghi rõ. Forecast timestamps phải là phút đóng cùng run, target tương lai chỉ dùng phân tích sau. Kiến trúc có thể nhận tín hiệu buýt/cấp cứu đã được phê duyệt về sau tại lớp policy, với cùng Gate độc lập và log đối chứng. [TraCI retrieval](https://sumo.dlr.de/docs/TraCI/Traffic_Lights_Value_Retrieval.html) · [TraCI state changes](https://sumo.dlr.de/docs/TraCI/Change_Traffic_Lights_State.html)
