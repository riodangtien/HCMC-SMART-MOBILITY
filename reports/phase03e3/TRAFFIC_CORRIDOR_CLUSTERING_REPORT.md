# C · Trục đường theo hướng tại Văn Thánh V2

Registry có 337 đoạn cùng tên OSM, cùng cấp hình học và hướng theo turn SUMO. Giữ chiều dài ≥80 m, tách tại nhánh/hợp lưu, bỏ vòng và ghép chiều ngược khi thỏa ràng buộc không gian và tỷ lệ chiều dài. Có 274 chiều đối sánh hai chiều, tương ứng 137 cặp. Kiểm đường đi toàn chuỗi PASS 337/337 cho ít nhất một loại xe. Đây là các đoạn đo hướng ngắn theo quy tắc, cần thẩm định corpus và định nghĩa trục với GVHD trước khi khái quát.

Train có đủ coverage cho 100 đoạn. Dashboard hiển thị 85 nhãn, 15 thiếu coverage evaluation và 237 thiếu coverage train. Chỉ đo xe đi vào cạnh đầu để tránh đếm lặp các cạnh sau.

| Biểu diễn | Phương pháp | Silhouette | DB | CH | Số đoạn theo cụm |
|---|---|---:|---:|---:|---|
| Shape | Ward k=2 | 0,368 | 1,053 | 58,15 | 61 / 39 |
| Magnitude | Ward k=2 | 0,530 | 0,930 | 54,89 | 10 / 90 |

ARI shape–magnitude −0,035 trên cùng 100 đoạn. Ward và K-means bên trong từng biểu diễn nhất quán hơn, ARI 0,960 và 0,930. Đường cong, số đếm và mất cân bằng hai hướng phục vụ mô tả. Quyết định mở/đóng làn cần capacity, an toàn, hình học, quy tắc can thiệp và đánh giá độc lập. `work/datasets/C-corridor-registry.json`, `work/visuals/C-shape-vs-magnitude.json`.

Kiểm từ panel theo hướng gồm bin đạt đỉnh, giá trị đỉnh, độ rộng theo bin, dòng ngoài peak, tốc độ và biến thiên giữa seed. Với cửa sổ một giờ, độ rộng có độ phân giải 10 phút. Sự tương tác với xe công cộng và tính đủ điều kiện làn ưu tiên cần kiểm riêng theo lane và occupancy. Hai đại diện shape theo khoảng cách tâm gần nhất là `corridor-611a9e0054f906d0` và `corridor-b655562dabbc6868`. Xem `work/visuals/interface-catalog.json`.
