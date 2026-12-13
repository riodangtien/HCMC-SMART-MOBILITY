# Quyết định phiên bản mạng

Không đủ dữ liệu để tạo Văn Thánh V3. Chưa có sơ đồ pha, mapping mặt bằng/cao độ được xác nhận, tốc độ và năng lực đã hiệu chuẩn hoặc tổ hợp ba site đủ điều kiện. Mạng Văn Thánh V2 được dùng ở chế độ đọc.

Tạo nhánh dữ liệu **synthetic-chain-v1** từ tọa độ nhân tạo và hướng đi thẳng C0→C1→C2. Mỗi nút có một luồng ngang và một luồng dọc, các cạnh dọc độc lập. Trong `fixture/network-diff.json` có hash netconvert ancestor và bản nghiên cứu, trạng thái pha gốc/mới, các link index và xác nhận giữ nguyên topology. Sáu detector E2 đặt trên sáu làn vào. Native green trục 22–24 s, nhánh 20–18 s, yellow 3 s và all-red 2 s mỗi chuyển tiếp. Các pha này thuộc fixture và chỉ được áp dụng trong mô phỏng.
