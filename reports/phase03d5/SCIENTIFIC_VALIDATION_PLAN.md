# Kế hoạch kiểm chứng khoa học

## Hai luồng đánh giá

**Kỹ thuật.** Khóa original run, network/route, mã và plans. Trước Phase 08 xác nhận hiệu chỉnh vùng Văn Thánh bằng dữ liệu hợp lệ hoặc tuyên bố rõ đây là mô phỏng tổng hợp. Tách fixture, trial 03E.0, validation và held-out test mới. Dùng common seeds, cùng baseline cohort, scenario manifests và cutoff. Tạo paired ledger cho S0–S3, forecast-on/off, route/departure-only, DPLA-off. Tách 30 seed × 4 ở BC là thiết kế tham chiếu, chỉ xác nhận số chính thức sau power/budget/quality và phê duyệt. Đơn vị phân tích là run/seed cơ chế độc lập. Không đếm xe, phút hoặc edge như replicate. Giữ aborted/incomplete và reporting reason.

**Thiết kế.** Nguyên mẫu Figma và interface chức năng nếu khả thi. Nghiên cứu thực trạng → design concepts → test vòng 1 → sửa → test vòng 2 đã khóa đối chứng. Mỗi người là một đơn vị; nhiệm vụ lặp trong cùng người dùng paired hoặc mixed effects nếu cỡ mẫu phù hợp. Mục tiêu UX là hiểu và sử dụng thông tin trong môi trường tĩnh. [Kế hoạch người dùng](USER_RESEARCH_PLAN.md) · [Protocol UX](UX_EVALUATION_PROTOCOL.md)

| KPI | Định nghĩa và gate |
|---|---|
| Travel time & completion | Thời gian chạy/response tách khỏi thời gian từ lịch xuất phát, actual arrivals và cutoff cận dưới. Ghi cả chưa đi/chưa đến, numerator, denominator. |
| Person-delay và fairness | Người-giây, ghi occupancy phân bố; so nhóm theo cận trên CI. Routine, không app, P4, buýt/khẩn cấp và từng hướng nếu đủ n. |
| Network speed, V/C và TTI | Ghi loại weighting và time window, v/C cùng đơn vị; TTI `T/T_free_flow` có nguồn và cùng tuyến. Để null khi thiếu mẫu số. |
| BTI và congestion duration | `(P95−mean)/mean` khi mean >0, không gộp cohort đã cắt khác. BC chọn V/C>0,95 trên ≥25% trục, phải khóa khung và nguồn trước áp dụng. |
| Xe cấp cứu | Thời gian từ điều xe đến tới hiện trường trong tình huống synthetic đủ state, tách khỏi duration loại xe. |
| CO₂ | Chỉ ước tính nếu mô hình phát thải/vehicle factors có nghĩa và source ghi rõ; không suy từ speed trung bình duy nhất. |
| MAE/RMSE/MAPE | Khóa đúng t+h, cùng subset và coverage. Công bố mẫu số MAPE tốc độ gần 0 và bổ sung WAPE/MAE, error theo regime. |
| KPI UX | ≥80% hiểu, ≥85% hoàn thành, ≥70 SUS, trung vị thích ≥4/5, thời gian median thấp hơn đối chứng. Acceptance báo riêng, ngưỡng BC ≥50% cần chốt vai trò phụ. |

Statistics pre-registration nêu estimand chính, multiplicity, ngưỡng, excluded flags, baseline, n tối thiểu theo expected variance, seeds độc lập, cluster bootstrap/CIs và khi nào chỉ mô tả. So nhiều policies có thể dùng paired/mixed models hoặc phép kiểm ranking đã chọn khi phù hợp, không mặc định ANOVA dù vi phạm giả định. Với fairness chọn non-inferiority margin và báo nhóm ít mẫu. Không dùng p>0,05 như chứng minh tương đương. Forecast drift báo coverage, input/outcomes và forecast fallbacks riêng.

| Loại dữ liệu | Cách dùng |
|---|---|
| OBSERVED | Có phép, nguồn, địa bàn, thời gian, schema quality, giới hạn quan sát. Dữ liệu đồ họa OSM là dữ liệu địa lý công khai, không là số đếm traffic quan sát được. |
| SURVEY | Người thật đồng thuận, giữ dữ liệu tối thiểu, tách khỏi app và hồ sơ trực tiếp. |
| SYNTHETIC | Input danh định, giả lập demand/cohort/occupancy/nhãn mock có giả định. |
| SIMULATED | Output chạy từ model/version/seed. Kết quả BC −19,9%, +29,7%, −31,5%, 9,2%, SUS 81,4, n=1.200/40 và 500.000 tác tử là **tham chiếu của BC**, không output của repo hiện hành. |
| ILLUSTRATIVE | Moodboard, sơ đồ ý tưởng, prompt/hình AI, storyboard, không bằng chứng dữ liệu hay prototype đã chạy. |
| UNVERIFIED | Chưa có nguồn, quyền hoặc điều kiện tái kiểm. Hiện theo dõi riêng, không cộng vào kết quả. |

BC mô hình trung mô BPR `t=t0[1+0,15(V/C)^4]` với PCU xe máy 0,25, bước 1 phút. Repo mô phỏng SUMO vi mô bước 1 s trong một vùng, nhu cầu tổng hợp vài nấc tải. Nếu đối chiếu dùng cùng OD/demand quy đổi, split giờ, comparator free-flow và KPI/units, báo hai nền độc lập. Không chuyển tỷ lệ BC sang SUMO như calibration. [SUMO TripInfo](https://sumo.dlr.de/docs/Simulation/Output/TripInfo.html)
