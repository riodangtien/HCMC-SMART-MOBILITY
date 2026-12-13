---
name: traffic-signal-optimization
description: "Audit chương trình đèn SUMO, xây và kiểm tra actuated, Max-pressure và forecast-assisted trong mô phỏng, với safety gate, kiểm chứng đèn thực tế và thí nghiệm S0/S1 ghép seed."
---

Đọc `services/signal_control/network.py`, `safety.py` và `reports/phase03d/SAFETY_GATE_REPORT.md` trước khi thử một junction mới.

1. Giữ nguồn mạng/demand và program native theo hash. Dựng mapping controlled link → lane, request index, foe bitset và chiều rẽ. Phân biệt controlled crossing được mô hình hóa với lớp người đi bộ được phép trên lane. Chỉ chọn junction có coverage và chuỗi native đã xác minh.
2. Một owner TraCI loopback. Policy chỉ trình target xanh; Gate chặn min/max/clearances, kiểu trạng thái, graph, timestamp và downstream. Theo dõi actual phase/lamp mỗi bước; ghi và dừng khi có lỗi an toàn hoặc mất kết nối. Giữ phương án fixed-time có thể khôi phục mà không nhảy pha.
3. Trong forecast-assisted, gom đủ phút đóng, hash model, kiểm độ phủ và dùng forecast-off cùng controller/weights. Dùng evidence ở cả mức target, hành động được duyệt, actual phase và KPI. Độ chính xác forecast riêng không đo tác động điều khiển.
4. Chạy fixture trước, rồi một junction; dùng cùng demand/seed/cutoff/kỳ đo cho từng policy. Ghi incomplete, starvation proxy, spillback, timing và phản ứng của các hướng. Chỉ mở rộng nếu audit và gate của từng site đạt.
5. Phép thử `python -B -m pytest tests/test_phase03d.py` và lệnh `python -B -m scripts.run_signal_experiment fixture outputs/tls-fixture-new` trong env SUMO đã khóa. Cần phê duyệt loopback theo môi trường.

[Sổ tay tín hiệu SUMO](https://sumo.dlr.de/docs/Simulation/Traffic_Lights.html) · [TraCI state change](https://sumo.dlr.de/docs/TraCI/Change_Traffic_Lights_State.html) · [Max-pressure](https://doi.org/10.1016/j.trc.2013.08.014)
