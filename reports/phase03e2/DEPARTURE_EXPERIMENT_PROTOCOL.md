# Giao thức tách tuyến và giờ

Khóa `simulation/configs/phase03e2-preregister.json` tại commit `6d994af`. Development seed 86100, 48 chuyến mỗi mạng. Reference seeds 86101/86102 đo bảng bin; validation 86111/86112 đánh giá residual; independent 86121/86122 so D0/D1/D2/D3. Fixture 360 chuyến, Văn Thánh V2 180. Cùng OD, class, route gốc, lịch gốc, seed, network và tín hiệu native-fixed cho các arm chính. Tải khác nhau giữa hai mạng, không gộp để suy hiệu ứng.

Cặp S1 độc lập với primary dùng pressure ở đúng một nút V2 và D0/D3 ghép seed 86121. D3 100%/100% là sensitivity riêng. D4 thiếu artifact forecast pre-trip và giữ BLOCKED. Nghiên cứu không chạy 120 lượt chính thức. Tiêu chí stop theo stage, collision/signal safety/vỡ cohort. Kết quả bất lợi, thất bại ban đầu và ngắt kết nối giữ nguyên.

Các outcome ưu tiên gồm completion, toàn cohort cutoff-limited từ giờ hành trình điều chỉnh, generalized cost, thời điểm đến so lịch gốc, person-delay, và peak tải theo bin. Báo mỗi cặp theo seed; không dùng xe như các quan sát độc lập cho kiểm định. Fairness và calibration không đặt ngưỡng suy rộng ngoài điều kiện đã được duyệt.
