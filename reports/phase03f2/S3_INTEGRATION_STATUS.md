# Trạng thái S3

| Arm | Thành phần thực chạy |
|---|---|
| S0-FIXTURE | Tín hiệu native fixed; observer kiểm actual. |
| S1-FIXTURE | Pressure thích ứng qua controller kế thừa tại j1/j2. |
| S2-FIXTURE | S1 + graph route và tối ưu giờ, theo participation/compliance synthetic. |
| S3-DPLA-OFF | S2 + CMS audit, tính person ratio; giữ quyền mixed. |
| S3-FIXTURE | S2 + CMS cung cấp eligibility, observer, FSM và safety gate, SUMO lane permission change nếu đủ điều kiện. |

Route changes 17–23 và departure changes 40–53 mỗi seed ở các arm S2/S3. S3-DPLA-OFF và S2 cho đúng cùng KPI paired trên cả ba seed. S3-FIXTURE kích hoạt và trả an toàn ở hai seed độc lập; seed còn lại giữ nguyên vì điều kiện không đạt suốt clearing. Đây là nghiệm thu kỹ thuật cho fixture đã chạy cả đường đi dương và từ chối. Không có tín hiệu CMS priority, DPLA Văn Thánh/S3 toàn hành lang còn BLOCKED.
