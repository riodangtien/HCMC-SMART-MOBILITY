# Kiến trúc Digital Twin

Unity là client trực quan của SUMO. Bắt đầu bằng replay có nhãn và đồng hồ mô phỏng, sau đó thêm snapshot trực tiếp khi có API tùy nhu cầu. Xử lý theo thứ tự `sequence` của một `run_id`, tải snapshot đầy đủ sau ngắt kết nối. Giữ hệ quy chiếu nguồn, gốc tọa độ và đơn vị mét, viết fixture kiểm chứng điểm gốc và chuyển đổi trục.

Ba chế độ theo KB `6 gồm hiện trạng mô phỏng, replay và thử kịch bản. Chỉ hiển thị KPI lấy từ run đã lưu. Asset tượng trưng có thể thay đổi nhưng không tác động hành vi giao thông. Số FPS, khung hình, bộ nhớ và độ lệch timeline được đo riêng.

Editor 6000.3.6f1 đã thấy ở Phase 00. Hub, giấy phép và URP sẽ được kiểm tra bằng dự án thử riêng khi đến mốc 3D. [Unity URP](https://docs.unity3d.com/6000.3/Documentation/Manual/urp/urp-introduction.html).
