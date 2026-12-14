# Nghiệm thu end-to-end

Pilot qua HTTP/WebSocket thật: S0 V2, S1-SINGLE, S2 routing H15, S2 departure D3, S3 fixture và S3-DPLA-OFF. Lượt S3 cùng seed tắt streaming làm đối chứng. Một lượt riêng được hủy trong lúc SUMO đang chạy. S3 V2, network sai và model sai bị chặn. Loại artifact hỏng trả 409. Forecast có dữ liệu và stale trả lý do đúng. CMS/DPLA hợp lệ trên fixture và UI chỉ đọc.

Chrome mở Console, kiểm network/catalog, click chạy S0 với seed 95321, thấy run ID và RUNNING, xem COMPLETED/KPI, bấm replay và lấy export. Swagger thực hiển thị danh sách operation. Phiên WebSocket có confirmed signal, vehicle, classification/forecast, routing, departure và CMS/DPLA theo kịch bản thích hợp. Replay cũ dùng bốn shape lịch sử, ghi nhãn RECORDED.

`pilot/http.jsonl`, `pilot/results.json`, WS transcript và `screenshots/browser-verification.json` là bằng chứng. Cặp stream on/off giữ SHA cho CSV chuyến, network-series, scientific summary và group KPI.
