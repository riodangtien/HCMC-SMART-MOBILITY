# Máy trạng thái DPLA trong mạng tổng hợp

| Trạng thái | Điều kiện vào và chuyển hợp lệ |
|---|---|
| NORMAL | Quyền mixed đã đọc lại từ SUMO. Chỉ mở cảnh báo khi trigger mới, topology đạt và không có hazard. |
| PRE_ACTIVATION_WARNING | Giữ mixed ≥180 giây. Cancel nếu trigger mất hoặc hazard. Sau thời gian này, sang CLEARING. |
| CLEARING | Giữ mixed, chờ làn và internal connector quan sát được trống, tín hiệu vào đỏ, dữ liệu mới và permissions đúng. Timeout 95 giây → NORMAL, giữ cohort. |
| PRIORITY_ACTIVE | Chỉ sau phê duyệt transition và readback thực tế. Không ép đèn theo cấp CMS. Theo dõi class và eligibility trên làn từng step. |
| DEACTIVATION_WARNING | Điều kiện off hoặc recovery đã an toàn. Giữ quyền đang hoạt động trong ≥180 giây. Nếu hazard tái xuất hiện, quay FALLBACK. |
| RETURN_TO_NORMAL | Cần lane và connector trống, tín hiệu vào đỏ và snapshot hợp lệ. Sau readback mixed, NORMAL. Nếu hết hạn, ABORTED. |
| FALLBACK | Giữ quyền đã xác minh; không đảo quyền lập tức. Chờ dữ liệu vật lý tin cậy và hết hazard trước khi bắt đầu cảnh báo trả làn. Watchdog 400 giây tính từ lỗi đầu. |
| ABORTED | Trạng thái kết thúc khi trạng thái quyền không xác minh được hoặc hết ngân sách phục hồi. Dừng simulation; không đoán readback hay tiếp tục phân tích run. |

Clock theo bước SUMO. Lệnh đổi quyền chỉ tại hai transition được duyệt, có readback ngay và kiểm sau mỗi bước. Một owner tiến simulation. Warning giảm theo clock; expected và actual ghi riêng. Khóa không tele­port, không xóa xe, không đổi hướng. Empty gate bảo vệ làn chính và connector, không ép xe đổi làn để đạt độ trống. Hai policy A/B đăng ký riêng cho off. H5 không trong tiêu chí nghiệm thu kỹ thuật.
