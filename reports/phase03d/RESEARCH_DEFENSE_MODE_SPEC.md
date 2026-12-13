# Đặc tả Research Defense Mode

Đối tượng dùng là hội đồng nghiên cứu và nhóm đề tài. Luồng thao tác gồm chọn policy, profile, trips, seed, chạy theo thứ tự để đối chứng, xem tiến độ và theo dõi đèn, rồi tra quyết định và KPI. Mode live tạo run mới và label LIVE SIMULATION. Mode RECORDED REPLAY đọc dữ liệu đã lưu, hiển thị thời điểm mô phỏng cũ và có thể xuất JSON theo khoảng, có snapshot/run ID thật.

Kết quả, lỗi, số xe chưa hoàn tất và nguyên nhân fallback đều truy xuất từ manifest. Hai UI tương lai dùng cùng ID, signal states, quyết định và snapshot v1. Nhãn quality và version được truyền qua schema. Viewer phải hiển thị vị trí, phase, queue, forecast status, sample time; panel so sánh phải cho phép giữ cùng cửa sổ và seed. Offline tương thích khi có local network, bundle, Python, SUMO, và model artifact trusted. Khi không đủ tài nguyên hoặc run lỗi, chuyển theo lựa chọn người dùng sang replay có sẵn và hiển thị rõ recording.

Phase 03D bàn giao CLI và export. UI đầy đủ, đồng bộ điều khiển từ Dashboard và Unity replay thuộc phase sau. [Hướng dẫn demo](DEMO_FOUNDATION_REPORT.md)
