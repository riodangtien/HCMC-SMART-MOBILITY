# Kiểm kê năng lực AI Engine

| Loại | Mô-đun và bằng chứng | Mức hiện tại |
|---|---|---|
| ML / DL | HistGB H5/H15 từ 03C, registry cố định. Persistence và historical median là baseline. Ridge, RF, HistGB không neighbor, ARIMA, LSTM, STGCN có artifact và phạm vi riêng. | HistGB sẵn cho suy luận mô phỏng trên đúng graph. Các mô hình còn lại là so sánh đã lưu. |
| Phân loại | Quy tắc tốc độ hiện tại, candidate HistGB t+5 so với logistic, RF, đa số và persistence | Quy tắc đọc dữ liệu mô phỏng. Candidate nghiên cứu ngoại tuyến. |
| Phân cụm | K-means, Ward, PCA của 03E.3. Bản ghi A/B/C và hai biến thể C | Mô tả nhóm tổng hợp. V/C thực và tác động chính sách chưa xác nhận. |
| Tối ưu | Route R1/R2/R3, departure D0–D3, reference replay của 03E.1/2 | V2 giới hạn pilot. D4 và ETA interval bị chặn. |
| Điều khiển quy tắc | Native fixed, pressure, CMS theo chuyến và FSM DPLA | V2 một nút. CMS/DPLA chỉ fixture. Cờ lỗi riêng theo từng run. |
| Mô phỏng | SUMO, TraCI, audit đồ thị, một đồng hồ, censoring và replay | V2 provisional và fixture tổng hợp, hash riêng. |

Locator quyết định gồm đề cương chính thức và báo cáo gốc Ch. 3.3–3.8, Sơ đồ 3.4–3.7, Bảng 4.10–4.18 và Hình 5.1–5.15. Sơ đồ 3.7 giúp đối chiếu consent, lựa chọn đổi giờ, cảnh báo làn và phản hồi. Các biểu đồ mẫu 1.200 người, MAPE ST-GCN 9,2% và mức giảm hành trình theo quận là nội dung của báo cáo gốc, không được dùng làm số đo Phase 03G. Điểm chặn lịch sử đến từ [RTM](../phase03d5/RESEARCH_REQUIREMENTS_TRACEABILITY.csv).
