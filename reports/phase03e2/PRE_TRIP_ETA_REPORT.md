# ETA trước chuyến đi

Optimizer chốt query ở as-of 0 trước khi chạy SUMO arm. Ước lượng baseline và các giờ khác trên cùng graph hash từ bảng thời gian đã đóng băng ở hai seed reference riêng từng mạng. Các edge minutes được tổng hợp theo khung 5 phút, trọng số vehicle-seconds. Chuyến tham chiếu trên fixture có cả nhánh dài để đo thời gian, không dùng trạng thái của chính run sẽ đánh giá. V2 dùng thời gian mô phỏng thực nghiệm, nhãn provisional. Không suy từ mô phỏng ra tốc độ quan sát ngoài hiện trường.

Trong nhật ký, `pretrip_eta_s` là arrival dự kiến ở lúc tạo file lịch; `departed_s` là giờ SUMO chèn xe; `arrival_s` là đích thực tế; `actual_travel_s` là thời gian thực sau khi chèn. ETA lúc mới chèn và ETA cập nhật trong hành trình là các mục riêng của Phase 03E.1 và không được ghép nhầm vào phép đo pre-trip này.

D4 có gate graph/version/schema, support theo cạnh, TTL 60 s và H5 đúng mốc trong ±30 giây của mục tiêu. D4 chưa được chạy vì không có nguồn HistGB causal phủ cửa sổ pre-trip; H15 không dùng, H30/H60 cần feasibility riêng. Reference bins là phương pháp thay thế có nhãn, không phải dự báo AI dài hạn. Sai số có dấu estimate − actual. `eta-by-group.csv` ghi MAE, RMSE, bias/median/P95, coverage với toàn lịch, phân theo horizon từ query, vClass, route và load. Calibration interval thuộc báo cáo riêng.

Cả 16 lượt primary có coverage nhãn ETA 100% trong cohort đã chạy. MAE từng lượt là 70,56–387,77 s tại fixture và 61,14–61,66 s ở V2. Tỷ lệ vị trí cạnh fallback free-flow tại V2 là 51.996/70.086, khoảng 74,19%, có lặp cùng cạnh qua các chuyến. Không suy tỷ lệ này thành tỷ lệ người nhận dự báo.
