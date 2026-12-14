# Kiến trúc Departure Optimization

1. Demand Schedule Adapter đọc lịch gốc, tạo Trip ID và query theo class/OD đã khóa, tách participation và compliance.
2. Optimizer kiểm timestamp, cửa sổ, consent, graph và route gốc. Tạo danh sách giờ hợp lệ, giữ phương án ban đầu.
3. Pre-trip ETA sử dụng frozen reference theo bin, fallback free-flow có lý do và cơ chế nhận forecast H5 nếu chứng minh được thời hạn, phiên bản và support.
4. `RouteGraph` cùng `RouteEngine` của Phase 03E.1 cung cấp turn restrictions, kiểm class, free-flow, A*/Yen. Nghĩa của generalized cost thống nhất theo giây tương đương.
5. Quy tắc cap khung giờ synthetic xét thiếu dữ liệu và slot hiện hành, rồi chọn cặp giờ–path tốt nhất đủ điều kiện. Chỉ người nhận và chấp nhận mới đổi file demand.
6. SUMO chạy một chủ kết nối TraCI. Xuất tripinfo, event, queue, network time series và KPI. Kịch bản một nút dùng đúng Safety Gate đã duyệt; runtime không sửa network.

Input lịch/route và JSONL quyết định được giữ cả trước và sau. Core tách khỏi giao diện demo và không yêu cầu dịch vụ ngoài. Giới hạn phương án là 11 thời điểm và tối đa hai đề xuất từ Yen cộng tuyến gốc mỗi thời điểm; đủ để thử cơ chế chứ không bảo đảm liệt kê mọi hành trình hợp lệ.
