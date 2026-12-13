# Ma trận câu hỏi và giả thuyết nghiên cứu

| RQ từ BC `1.9 | Đối chiếu ĐC I.3/I.5 | Estimand, bằng chứng hiện tại và cổng |
|---|---|---|
| RQ1 Hệ tích hợp giảm thời gian giờ cao điểm bao nhiêu? | Lưu thông là bối cảnh hỗ trợ nhiệm vụ thiết kế | S3–S0 trên cùng planned cohort, mạng, thời tiết, khung giờ và seed. 03D chỉ S1 một nút, có kịch bản bất lợi. |
| RQ2 ST-GCN so với mô hình truyền thống? | Công nghệ hỗ trợ giao diện, không thay UX | H15 khóa chung, MAE/RMSE/MAPE/coverage, kiểm lợi ích graph. 03C có baseline và STGCN biến thể, chưa chứng minh mục tiêu BC. |
| RQ3 DPLA ảnh hưởng nhóm ưu tiên và không ưu tiên? | ĐC đánh giá hiểu quy tắc và khả năng tiếp cận; triển khai trong sim | S3–S2 và S3–S0 theo người/nhóm, no-phone sensitivity. Chưa có DPLA. |
| RQ4 Tỷ lệ tham gia ảnh hưởng hiệu quả ra sao? | Đo thái độ và khả năng dùng, tách ý định/tuân thủ | Sensitivity 0–100% mô phỏng, giữ biến eligibility, nhận/chấp nhận/tuân thủ riêng. Chưa chạy. |
| RQ5 Nguyên tắc nào giúp hiểu, tin và làm theo? | Trọng tâm ĐC với hai vòng người dùng thật | So A/B counterbalance, đo hiểu, hoàn thành, thời gian, SUS, thích và acceptance. Chưa thu dữ liệu. |

| H / nội dung | Độc lập, phụ thuộc, trung gian và kiểm soát | Phương pháp, mẫu, thống kê và cổng | Minh chứng |
|---|---|---|---|
| H1 S3 giảm thời gian giờ cao điểm ≥15%, p<0,05 | Kịch bản → phút/chuyến. Tham gia/tuân thủ trung gian. Khóa demand, seed, profile và window. | Tất cả scheduled, so S3/S0 theo run, paired effect và CI, t ghép cặp nếu phù hợp hoặc phương pháp đã chốt. Báo coverage, không hoàn tất và hiệu ứng. | BC tham chiếu −19,9%. 03D không có S3, không xác minh H1. |
| H2 Tốc độ 17–19h tăng ≥20% | Kịch bản → speed mạng trong khung giờ. Tham gia trung gian. Chốt trọng số theo BC và lưu khác với speed SUMO hiện tại. | Mẫu theo seed, báo thước đo và cửa sổ, delta/CI. Chỉ ánh xạ profile giờ khi hợp thức hóa giờ và nguồn. | BC +29,7% tham chiếu. 03D có một profile chiều và speed mô tả, không đạt bằng chứng H2. |
| H3 ST-GCN tốt hơn ARIMA/RF/LSTM và MAPE <10% | Model → sai số speed H15. Trung gian N/A. Cùng valid keys, lookback, horizon và cutoff. | MAE/RMSE và MAPE có ngưỡng gần 0, matched comparisons, coverage và run-level dispersion. DM chỉ nếu chuỗi lỗi đủ và điều kiện phụ thuộc đúng. | BC 9,2% tham chiếu. V2 không dùng ngưỡng BC làm tuning, chưa chứng minh H3. |
| H4 Tác dụng phi tuyến, bão hòa dần, điểm uốn 40–70% | Tỷ lệ tham gia → delta travel time. Tiếp nhận và tuân thủ trung gian. Giữ demand/seed/profile, crowding. | Sensitivity 0–100%, preregister các mức tuân thủ riêng, báo marginal benefit và CI/knot nếu đủ lực. Nếu không đạt điều kiện, chỉ mô tả. | Bảng 4.20 chỉ mô phỏng tham chiếu, chưa có S2/S3. |
| H5 Nhóm ưu tiên cải thiện, nhóm không ưu tiên không xấu | Bật DPLA/CMS → time theo nhóm/person-delay. Tham gia chuyển tuyến trung gian. Khóa tải/seed, P-class rules và all-scheduled. | S3–S2 và S3–S0, chốt biên delta upper CI/noninferiority với GVHD trước chạy; phân tầng mode, P4/không thiết bị/không dời giờ. | Chưa có DPLA. Nguy cơ trade-off gợi ý từ 03D, chưa test H5. |
| H6 Usability và acceptance tốt | UI đối chứng/prototype → SUS, hiểu, hoàn thành, thời gian, prefer, acceptance. Có thể xem hiểu/tin là trung gian thăm dò, khóa task/order và thiết bị. | Người trưởng thành thật, A/B counterbalance, SUS ≥70 theo ĐC; ≥75 và acceptance ≥50% theo BC là mục tiêu cần chọn nâng cao. | 81,4 và 58,6% BC là mô phỏng, chưa người dùng thật. |

Xác định trước chỉ số chính, phân tầng, missing denominator, ngưỡng/phương pháp và điều kiện kiểm định. Không suy trung gian nhân quả từ một thang điểm SUS hoặc tương quan giữa intention với time-loss.
