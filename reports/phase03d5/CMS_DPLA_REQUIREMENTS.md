# Đặc tả CMS, DPLA và tối ưu person-delay

## CMS theo chuyến

Dùng `s = 0,35U + 0,20O + 0,20M + 0,15A + 0,10F` với components 0–1 và `CMS_100 = 100 × s` nếu trình bày thang BC. BC Bảng 3.2 ghi AHP từ 8 chuyên gia giả định, CR=0,06 theo báo cáo. Không diễn giải như có 8 chuyên gia thật.

| Biến | Chuẩn hóa đã đọc tại Bảng 3.2 | Hành vi prototype đề xuất |
|---|---|---|
| U | 1 đưa đi cấp cứu; 0,5 lịch khám đã đặt; 0 khác | Claims synthetic theo mục đích, P0 phương tiện đang làm nhiệm vụ xử lý riêng |
| O | min(số người/4, 1) | Occupancy dữ liệu giả, khảo sát cấu hình; không Camera nhận dạng |
| M | Bus/metro/xe đạp 1, xe ≥3 người 0,7, xe máy 0,3, ô tô 1 người 0 | Định nghĩa giao nhau nếu nhiều điều kiện, kiểm trường hợp BC chưa liệt kê |
| A | Cờ nhu cầu tiếp cận 0 hoặc 1. Bảng đề cập người khuyết tật, ≥75 tuổi, người mang thai đi khám | Claim giả tối thiểu, không cần hồ sơ thật |
| F | 1 nhận dời giờ/tuyến, 0 không nhận | Ghi riêng đo ý định và tuân thủ. Kiểm nhóm không linh hoạt và không điện thoại, cho phép ablation F=0/quy tắc không phạt sau phê duyệt |

| Loại hành trình ở BC Bảng 3.3 | Bình thường | Cao điểm | Sự cố | Mưa ngập |
|---|---|---|---|---|
| Cấp cứu/cứu hỏa đang làm nhiệm vụ | P0 | P0 | P0 | P0 |
| Buýt/BRT/đưa đón học sinh | P2 | P1 | P1 | P1 |
| Xe ≥3 người | P3 | P2 | P2 | P3 |
| Người khuyết tật/người cao tuổi đi khám | P2 | P2 | P1 | P1 |
| Giao hàng/logistics | P4 | P3 (văn bản ghi ngoài khung 7–9, cần đối chiếu cột) | P4 | P3 |
| Ô tô một người | P4 | P4 | P4 | P4 |
| Xe máy | P4, giữ làn hỗn hợp riêng theo nguồn | P4 | P4 | P3 ở tuyến tránh ngập |

Sơ đồ 3.5 riêng cho phân cấp bằng CMS có P1 ≥70, P2 50–69, P3 30–49, P4 <30 và nhánh không yêu cầu ưu tiên chuyển P4. Chưa chốt ranh giới số lẻ và precedence với Bảng 3.3, hoặc quyền theo nhà vận hành với người không app. Đưa P0 synthetic ưu tiên khẩn cấp thành rule độc lập khi policy được duyệt. Tách tự động chọn thông tin hữu ích với việc cấp quyền ưu tiên; dùng shell guest, lý do, khiếu nại demo, tự xóa score sau chuyến, chỉ lưu aggregate an toàn. Loại nghề nghiệp, thu nhập, vi phạm và nơi cư trú khỏi logic. Không dùng để từ chối dịch vụ hay cấp quyền đường thực.

## DPLA giả lập

BC `3.5.3 và Sơ đồ 3.6 mô tả ≥3 làn mỗi chiều, làn sát dải phân cách, cập nhật 60 s, V/C dự báo H15 >0,85, tỷ lệ **người** P0–P2 ≥12% và làn an toàn không thi công/sự cố. Tắt khi V/C <0,70 hoặc tỷ lệ <8% liên tục 10 phút, cần chốt 10 phút áp dụng toàn biểu thức hay riêng tỷ lệ. Báo trước 180 s khi bật và trả. Các số này là giả định nghiên cứu chưa được hiệu chỉnh hoặc thông qua. H15 hiện chỉ dự báo tốc độ, không dùng thay V/C.

| State | Điều kiện chuyển đề xuất |
|---|---|
| NORMAL | Kiểm topology/chiều, đếm làn, lane eligibility, fresh capacity và prevalence, người duyệt phiên bản sim |
| PRE_ACTIVATION_WARNING | Đếm 180 s thời gian mô phỏng, cancellation nếu bất kỳ điều kiện nào mất |
| CLEARING | Đợi occupancy dưới ngưỡng đã khóa và chuyển làn mô phỏng hợp lệ, có watchdog; không đổi hướng tự động |
| PRIORITY_ACTIVE | Chỉ theo policy mock, theo dõi gate người không ưu tiên, luôn giám sát sự cố và lưu lượng người |
| DEACTIVATION_WARNING | Theo điều kiện đã duyệt và đếm 180 s; xác minh occupancy/lối thoát |
| RETURN_TO_NORMAL | Khôi phục quyền làn mặc định trong sim sau kiểm và ghi xác nhận |
| FALLBACK | Qualify stale/incident/mất sensor, giữ trạng thái an toàn, giảm tác động và kết thúc theo trình tự, không ép đổi làn |

## Tối ưu theo người và độ công bằng

Tách `vehicle-delay = Σ d_k`, `person-delay = Σ n_k d_k`, `weighted = Σ n_k w_k d_k`. Giữ baseline delay/free-flow, thời gian đỗ/nối chuyến và all-scheduled handling có version. Occupancy `n_k` khai báo phân bố synthetic theo loại xe, n≥0 theo mô hình, bus stratify theo giờ và tình huống, độ không chắc chạy sensitivity, không lấy capacity làm occupancy hoặc mặc định biết hồ sơ. `w_k` và giới hạn BC `V_j/C_j ≤1,05` cần phê duyệt riêng. Giữ thống kê theo phương tiện, người, nhóm P4, không thiết bị/không dời giờ, cấp cứu và từng hướng, báo số chuyến không hoàn tất và khoảng bất định. Chốt fairness non-inferiority biên trước khi thực nghiệm.
