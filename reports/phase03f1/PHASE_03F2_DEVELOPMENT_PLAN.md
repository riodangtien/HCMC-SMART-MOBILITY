# Kế hoạch 03F.2 chờ phê duyệt

1. Chốt với GVHD D5-08–11, lựa chọn supervised fixture, capacity synthetic rõ provenance, giả định occupancy/ngưỡng và nhánh P0. Phase 03F.1 không cấp phép thực thi.
2. Chốt test fixture lane geometry, ≥3 làn đúng chiều, liên thông và vị trí, changing permissions in simulation, safety/fallback và tín hiệu chéo. Chỉ mở V2 sau khi có kiểm chứng độc lập về geometry, capacity, signal và an toàn.
3. Đặc tả FSM mô phỏng trước khi code. NORMAL → cảnh báo ≥180 s → clearing → active; cảnh báo trả → safe return. Lưu event mô phỏng, stale TTL, abort, recovery và tests với mưa/ngập/sự cố/thi công/missingness.
4. Đăng ký thí nghiệm S3–S2/S3–S0 và DPLA-off, matched seeds/demand, toàn scheduled. Chốt biên non-inferiority và KPI người không ưu tiên, người không app, nhóm lịch cố định, hành lang lân cận và độ tin cậy cấp P0. Báo cả adverse nếu vượt biên.
5. Qua kiểm độc lập safety, fairness, replay và RTM trước bàn giao. Kết quả thí điểm fixture được đánh giá trong phạm vi mô phỏng đã duyệt.
