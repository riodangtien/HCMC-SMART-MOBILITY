# Vòng đời và xóa điểm

CREATED → ACTIVE → COMPLETED, EXPIRED hoặc REVOKED → PURGED. Ba trạng thái kết thúc được giữ dưới dạng nguyên nhân xóa trong receipt hiện tại, không giữ ID/score. Clock chỉ tăng. Active read tính từ context/claims, không có score cache. Hạn response sớm nhất là hạn trip hoặc hạn claim đủ điều kiện. Tại expiry trip, xóa biến tham chiếu nội bộ tới trip và claim; correction cũng bị chặn. Đọc lại receipt trả current_trip=null và basic planning.

Unit tests kiểm termination từng nguyên nhân, trip hết hạn, revoke, claim hết hạn, chống clock rollback và scope. CLI export là artifact tường minh với dữ liệu tổng hợp để tái lập, tách với session. Purge mock không xóa các bản sao file do người chạy tạo mới ngoài session; schema khách quy định NO_STORE cho app về sau.
