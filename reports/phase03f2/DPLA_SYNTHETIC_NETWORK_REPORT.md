# Mạng thử nghiệm dpla-lab-v1

Mạng v1 được sinh từ nodes/edges/connections PlainXML và netconvert SUMO 1.29.0. Tọa độ mét cục bộ. Hai chiều main_e/main_w mỗi chiều ba làn; hai nút điều khiển j1/j2; hai hướng vòng tránh; có luồng ngang hai bên, bus, xe máy, ô tô và xe khẩn cấp tổng hợp. Quản lý làn phía trong main_e_2 dài 245,60 m, storage proxy 32 xe quy đổi 7,5 m. Chiều ngược giữ mixed. Hai làn chung cùng nối về hướng ra; đường vòng có tuyến hợp lệ theo graph.

Dữ liệu gồm laneAreaDetector hướng vào nút và ba induction loops tại đầu main_e, cùng ledger nguồn/hash. Nền giả lập sự cố, ngập và thi công bằng cờ safety. Không giả lập tác động vật lý của ngập. Mạng Văn Thánh V2 giữ nguyên. Hình từ tọa độ fixture ở `visuals/network-geometry.png` và cấu hình ở `work/network`. [SUMO PlainXML](https://eclipse.dev/sumo/docs/Networks/PlainXML.html)
