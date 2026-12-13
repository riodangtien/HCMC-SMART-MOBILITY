# Ranh giới nghiên cứu

**PROVISIONAL.** Bbox WGS84 (tây, nam, đông, bắc) là **106,7080° E, 10,7885° N, 106,7250° E, 10,8033° N**. Điện Biên Phủ và các nút J1–J7 là vùng quan tâm. Bbox kỹ thuật được mở đủ để giữ các nhánh quanh Hàng Xanh, Văn Thánh, Tân Cảng và đầu Nguyễn Hữu Cảnh – Ngô Tất Tố. Giữ cụm liên thông yếu lớn nhất. Các đoạn giao ranh có thể tiếp tục đến nút đóng của OSM, vì vậy đường bao nét đứt biểu thị truy vấn, không phải đường cắt cứng một phần chính xác của mọi cạnh.

Nguồn và GeoJSON dùng EPSG:4326 với thứ tự kinh độ, vĩ độ. Phân tích bản đồ dùng EPSG:32648. Snapshot lưu hệ tọa độ XY của SUMO theo mét và thông tin chuyển đổi/offset trong `network.net.xml`. Dữ liệu OSM có hướng, tên, số làn, tốc độ, lớp cầu/hầm khi có tag; trường vắng giữ null và tách khỏi giá trị mô hình suy ra.

Những phân tích cần GVHD xác nhận gồm ranh nghiên cứu chính thức, lịch khảo sát, các điểm đếm xe, thiết bị được phép và cách gắn tuyến buýt. Không suy diễn bến/ga thành tốc độ, tải hoặc hành vi quan sát đã đo. [Chọn khu vực](AREA_SELECTION.md) và [nguồn](DATA_SOURCE_REGISTER.md).
