# Ma trận ngữ cảnh nghiên cứu

| Loại từ Bảng 3.3 | Bình thường | Cao điểm | Sự cố | Mưa/ngập |
|---|---|---|---|---|
| Xe cấp cứu/cứu hỏa đang làm nhiệm vụ | P0 | P0 | P0 | P0 |
| Buýt/BRT/xe học sinh | P2 | P1 | P1 | P1 |
| ≥3 người | P3 | P2 | P2 | P3 |
| Nhu cầu tiếp cận và khám theo lịch | P2 | P2 | P1 | P1 |
| Logistics | P4 | P3 ngoài 7–9 nếu giờ được biết | P4 | P3 |
| Ô tô một người | P4 | P4 | P4 | P4 |
| Xe máy | P4 | P4 | P4 | P3 nếu tuyến tránh ngập |

Trường hợp logistics trong 7–9 hoặc thiếu hour abstain. Xe máy mưa/ngập có flag false giữ P4, flag unknown abstain. Cùng chuyến khớp nhiều hàng khác cấp trả unresolved và tất cả các hàng. Context-only dùng ô hợp lệ; context override dùng context nếu có, dùng threshold khi không có hàng áp dụng; conservative chỉ giữ nếu hai nguồn đồng ý. P0 độc lập xuất kết quả mô phỏng qua mọi variant khi đủ chứng cứ. 26/38 chuyến đủ so sánh cho cấp khác nhau, 84 trường hợp ngữ cảnh unresolved. Ví dụ bus một người giờ cao điểm có 35 điểm P3 theo ngưỡng và P1 theo ngữ cảnh trong ca test.
