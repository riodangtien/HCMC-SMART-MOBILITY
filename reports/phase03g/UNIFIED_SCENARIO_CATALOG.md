# Kịch bản được thừa nhận

| Scenario ID | Network | Module khi live |
|---|---|---|
| S0 | Văn Thánh V2 | Native fixed |
| S1-SINGLE | Văn Thánh V2 | Pressure một nút 2146838337 |
| S2-ROUTING-PILOT | Văn Thánh V2 | Native fixed, R2 nếu forecast off, R3 H5/H15 nếu registry hợp lệ |
| S2-DEPARTURE-PILOT | Văn Thánh V2 | Native fixed, D3 với frozen historical reference |
| S0-FIXTURE | dpla-lab-v1 | Fixed |
| S1-FIXTURE | dpla-lab-v1 | Pressure hai site fixture |
| S2-FIXTURE | dpla-lab-v1 | Pressure, routing/departure theo optimizer fixture |
| S3-DPLA-OFF | dpla-lab-v1 | S2 fixture và CMS, tắt DPLA |
| S3-FIXTURE | dpla-lab-v1 | S3-off và DPLA reference, estimator nhu cầu tổng hợp |

S2 toàn hành lang V2, S3 V2, DPLA V2, D4 và định danh thật BLOCKED. Kết quả `catalog` và manifest công bố trạng thái ENABLED, DISABLED, AVAILABLE, DEGRADED, FALLBACK, BLOCKED hoặc NOT APPLICABLE. Phân cụm và fairness khả dụng ngoại tuyến. V2 cho low=48 hoặc pilot=120 chuyến chiều; fixture cho low/peak/surge theo tỷ lệ biến đổi demand đăng ký 03F.2. Các định nghĩa và manifest lịch sử giữ nguyên.
