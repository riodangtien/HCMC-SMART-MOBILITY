# Tích hợp SUMO và TraCI

Primary dùng SUMO 1.29.0 headless, loopback, 1 s, chung clock. Adapter kiểm actual phase và RYG, getAllowed, vehicle class, occupancy, internal connector, departures/arrivals và collision/teleport. Quyền named vClass được sao y baseline hoặc readback đúng tập restricted. Dữ liệu quan sát, ảnh chiếu hợp đồng và trace phân tầng tách biệt. Điều khiển tín hiệu kế thừa và chỉ dùng duration safe. Không có lệnh phase courtesy theo P0/P2.

Trong S2 và S3 dùng RouteGraph và Departure Optimizer từ Phase trước với speed profile synthetic khóa trước theo bin. Khớp OD, ID, type, original hash, cửa sổ và cấp quyền. Không truy cập VNeID hoặc hạ tầng thật. [TraCI Change Lane State](https://eclipse.dev/sumo/docs/TraCI/Change_Lane_State.html) · [TraCI Python](https://eclipse.dev/sumo/docs/TraCI/Interfacing_TraCI_from_Python.html)
