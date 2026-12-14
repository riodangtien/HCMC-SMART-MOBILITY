# Nghiệm thu HTTP, WebSocket và trình duyệt

| Ca thử | Điều cần thấy |
|---|---|
| S0 Văn Thánh V2 | POST 202, cùng idempotency key trả cùng run, sửa nội dung trả 409, worker hoàn tất, socket reconnect từ sequence đã nhận |
| S1 một nút | Worker và SUMO hoàn tất, có confirmed signal và snapshots |
| S2 routing H15 và departure D3 | Hai lượt độc lập hoàn tất, routing có forecast/classification, departure có summary và ghi simulation metadata |
| S3 và S3-off | Cả hai hoàn tất trong fixture, CMS và DPLA projection đúng scope |
| S3 streaming on/off | Bốn SHA khoa học khớp, không dùng latency làm tiêu chí parity |
| Gate cấu hình | S3 Văn Thánh và sai model trả 422, không tạo job |
| Hủy khi đã chạy | Từ checkpoint quan sát đầu, trạng thái CANCELLED qua WebSocket |
| Restart sau ngắt | Đánh dấu FAILED/INTERRUPTED, giữ partial và run ID, job mới hoàn tất |
| Replay và export | Bốn format, loại artifact bị hỏng trả 409, kiểm CRC và SHA của sample export |
| Console và Swagger | Chrome mở UI, click Start, xem trạng thái/KPI, replay, rồi render OpenAPI operation list |

Dữ liệu thực thi nằm trong `work/pilot-final/results.json`, `http.jsonl`, các WS transcript, `work/recovery-final/recovery-results.json` và `work/screenshots/browser-verification.json`. Pilot đầu giúp phát hiện lỗi trình đọc record chưa đủ dòng và lỗi chọn verifier sau khi bổ sung kiểm tra đường dẫn. Bản nghiệm thu có kiểm thử hồi quy riêng cho cả hai trường hợp.
