# Ngưỡng tham chiếu và làm tròn

Dùng các nửa khoảng [0,30), [30,50), [50,70), [70,100] tương ứng P4, P3, P2, P1. Compare raw Decimal; display làm tròn half-up đến hai chữ số. Ví dụ raw 69,999 hiển thị 70,00 song level vẫn P2, kèm lý do dùng raw. 10 case từ 0 đến 100 kiểm cả hai biên display có thể chạm ngưỡng. P0 nằm ngoài phép phân loại điểm.

`A-threshold.csv` lưu raw, display, expected và actual. Thiếu điểm không suy cấp P4, phương án đi thông thường luôn hiện. Sơ đồ 3.5 dùng P4 cho không yêu cầu, được giữ dưới dạng nguyên tắc đi cơ bản trong prototype. Precedence chính thức còn chờ D5-08.
