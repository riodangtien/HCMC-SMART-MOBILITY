# Đồng thuận và giới hạn dữ liệu

Opt-in mock dùng trong một session/chuyến để phân tích điểm. Declined giữ planner cơ bản và không có điểm. Trường hợp bus/BRT/xe học sinh có thể có mức tham chiếu ngữ cảnh từ claim mode synthetic của operator. Guest view không hiển thị điểm hoặc profile. Revoke chặn sử dụng claims và purge record/correction. Không có điểm người, kho identity, DB, camera, VNeID hoặc báo cáo rank.

Do prototype không có client/HTTP, contract chỉ định NO_STORE và reset current trip khi thu hồi. Cần test purge qua cache, client/server replica và offline khi có UI/backend thật. Gói bằng chứng chỉ lưu ca thí nghiệm synthetic chủ đích và aggregate từ SUMO. Các đặc tính runtime không dùng để tuyên bố tuân thủ pháp luật.
