# Graph tuyến đường và điều kiện di chuyển

Đọc mạng V2 đúng SHA-256 `76ec65afc81fc219875c07853e5c5fbd0e2a330b76f24088c1f25fb2f5392dd5` và file route-guards, giữ nhãn PROVISIONAL. Mỗi cạnh ngoài trong graph có junction đầu/cuối, chiều dài và tốc độ chuẩn, vClass được SUMO cho phép và chỉ số kết nối lane-level. Kết nối cần có từ lane vào đến lane ra, và lane nội đầu tiên cho phép loại xe nếu tồn tại. Giữ internal link làm kiểm chứng topology, chỉ xuất cạnh ngoài trong sequence định tuyến. Cấm rẽ via-node và via-way theo guards V2. Không thêm turn khi hai cạnh chỉ trùng junction hoặc gần nhau trên bản đồ; metro và đi bộ nằm ngoài vClass hỗ trợ.

Graph tìm đường theo chuyển động có hướng. Yen giữ prefix, cấm spur đã dùng, bỏ tuyến lặp. Mỗi tuyến trả về được kiểm tra lại bằng đồ thị. Khi cập nhật trong SUMO, kiểm đầy đủ prefix đã đi cùng tuyến mới, từ lane hiện tại và cùng đích. Cấu hình buýt có dừng theo route được bảo vệ. Có thể có thay lane sau cạnh đầu; SUMO vẫn là điểm xác nhận áp dụng cuối cùng.

Fixture `route-choice-fixture-v1` đứng riêng với 8 cạnh ngoài và hai tuyến hợp lệ origin → exit. Nhánh short có chương trình tín hiệu cố định riêng của fixture. Nhánh long dài hơn và không qua đèn đó. Fixture cũ synthetic-chain-v1 và mạng Văn Thánh V2 giữ độc lập. Số liệu và hash trong `work/evaluation/graph-audit.json`.
