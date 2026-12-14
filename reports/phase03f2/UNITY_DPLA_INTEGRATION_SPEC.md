# Hợp đồng Unity Digital Twin

Unity đọc frame đã quan sát từ SUMO, local x/y theo mét, đường/lane, hướng, loại xe, time, tín hiệu, sự cố và DPLA status. Mỗi frame có tối đa 12 xe quan sát được ở làn, slot cục bộ chỉ để vẽ, không theo dõi người qua frame. Replay có hash mạng, run ID và structured source. Render trạng thái chọn token kèm nhãn. Khi timestamp mất thứ tự hoặc phiên bản không khớp, hiển thị unavailable thay vì suy trạng thái. Giữ trạng thái làn thật từ adapter, không cho Unity ra lệnh hoặc tự tính kết quả. Chưa dựng scene.
