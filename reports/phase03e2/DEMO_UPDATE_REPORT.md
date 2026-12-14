# Demo Defense Mode

`scripts.demo_phase03e2 query` chọn tuyến gốc, thời điểm, cửa sổ, p/c của demo live, chế độ D0–D4 và consent. Kết quả JSON có cả phương án giữ nguyên, mô tả source và nút chấp nhận/từ chối. `live` có cờ bật/tắt routing và departure, tải, p/c và seed, sinh run thử nghiệm riêng. `replay` đọc manifest check SHA và KPI, không khởi chạy SUMO. Biểu đồ cùng run IDs nối với `figure-provenance.csv`.

Không dựng website hay nối VNeID thật. Chạy live và đọc recorded replay ghi nhãn khác nhau. Demo tính ETA và lịch từ reference đã đóng băng và XML synthetic thay vì dùng tuyến/kết quả viết sẵn để minh họa AI thắng.
