# S1-C điều phối có hỗ trợ dự báo

Dùng đúng HistGB H5/H15 từ registry Phase 03C, pin `7209a8cd27fc5d00395d8ee0f1226ff2d74880e6d5c124815ed23446f9545b8d` và kiểm model/data/graph SHA-256. Không fit lại, giữ LSTM/STGCN ở đối chứng offline. Suy luận theo phút đóng, batch hai horizon cho hai cạnh downstream khi có speed. H5 dùng để hiệu chỉnh pressure; H15 ghi theo dõi. `waiting_vehicle_s` và `green_fraction` để thiếu trong adapter phiên bản này. Age/queue hiện tại vẫn đến từ observer.

Chỉ dùng response AVAILABLE có speed hữu hạn 0–45 m/s, thuộc miền train S0 theo speed/density p01–p99, nới 25% biên, ít nhất 40 mẫu mỗi cạnh. Thêm giới hạn age 60 s và graph đúng. Term pressure giảm `2,5 × clamp((v_current − v_H5) / v_limit, 0, 1)` cho movement hướng tới cạnh có hiệu lực. Giá trị tương lai chỉ chỉnh điểm pha, Safety Gate chốt duration. FALLBACK của model vẫn được ghi nhưng policy quay về feedback hiện tại. UNKNOWN/UNAVAILABLE hoặc outlier cũng quay về pressure. Tần suất engine fallback tách với native-program fallback.

Theo dõi distribution shift vì mô hình fit từ S0 mà chạy trên S1. Artifact `forecast-shift.csv` ghi status, support, origin và nhãn đo cùng cạnh/phút ở t+h, chỉ dùng hậu kiểm. Điều kiện ước lượng online không có tất cả feature SUMO meanData offline nên phụ thuộc độ phủ và thiết kế. [Ablation forecast-on/off](FORECAST_ABLATION_REPORT.md)
