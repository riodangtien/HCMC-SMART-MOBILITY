# Kế hoạch Phase 03G chờ phê duyệt

1. Khóa model registry HistGB H5/H15, LSTM/STGCN và nguồn drift. Đặt version cho training/validation/test, schema và policy per run. Chốt ba nhãn ground truth và dải UX trước classifier và confusion matrix raw/normalized.
2. Đăng ký H15 routing holdout với seed mới và strict causal TTL/fallback. H30/H60 tiếp tục audit coverage và long runs. Với ETA, cần đủ calibration blocks và kiểm coverage theo mạng/peak. Không suy V/C từ forecast speed.
3. Tách theo chức năng. Forecast, classifier, clustering là ML và statistical inference; Smart Routing/Departure là tối ưu, Signal Safety Gate/CMS/DPLA là quy tắc. So baseline và lý do riêng cho mỗi mô-đun. Giữ policy chưa phê duyệt cho nghiên cứu.
4. Thiết kế Scenario Orchestrator một owner, closed-minute snapshot, versioned unified data contract, causality/replay/version mismatch tests. Dashboard/Citizen/Unity đọc output, không tạo trạng thái. Đánh giá calibration, explainability, fairness theo nhóm, missing/stale fallback và P0.
5. Đánh giá lại các gate học thuật/geometry/capacity trước mở scope mạng mới. Giữ ROU-06/10 và Văn Thánh DPLA BLOCKED. Mốc hiện tại dừng ở bàn giao 03F.2.
