# Defense Mode CLI

`scripts.demo_phase03e1` có ba lệnh. `query` chọn graph/OD/vehicle/R0–R3, thời điểm và nguồn replay tùy chọn, in các tuyến hợp lệ, ETA và biến thể data quality. Có thể tắt forecast hoặc chọn horizon. `sim` chạy một trial riêng và tùy chọn p/c/seed/load. `replay` xác minh stream hashes và đọc KPI chính cho tối đa hai lượt cùng lúc. Các thử nghiệm manual ghi riêng và không đi vào số liệu đăng ký.

Demo không mở SUMO GUI. Chạy live tạo kết quả mới, replay đọc artefact đã sinh. UI bảo vệ, kết nối VNeID và điều khiển tín hiệu không thuộc milestone.
