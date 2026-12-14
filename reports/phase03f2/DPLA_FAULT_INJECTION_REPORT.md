# Kết quả tiêm lỗi

12 lượt riêng từ seed phát triển. Tình huống được đưa vào đầu đọc snapshot hoặc adapter, ghi cả snapshot SUMO gốc và overlay. Lỗi mất kết nối được mô phỏng bằng đóng kết nối TraCI thật của lượt. Không tạo va chạm hoặc phương tiện bất hợp lệ ngoài fixture để ép điều kiện.

| Tình huống | Hành vi quan sát |
|---|---|
| Occupied, stale, thiếu detector, signal mismatch | Đề xuất bị hủy hoặc từ chối; quyền mixed giữ nguyên; 4/4 lượt hoàn tất. |
| Ngập, thi công, thiếu capacity | Không mở làn; các lượt hoàn tất. |
| Incident khi active | FALLBACK giữ restricted; sau khi gỡ cờ, cảnh báo lại và trả quyền tại t=721. Lượt hoàn tất. |
| Disconnect | FAILED tại lần thử t=365, 117/558 chuyến tới trước khi dừng. |
| Controller exception | FAILED tại t=350, 108/558 đã tới. |
| Unexpected class trên đầu quan sát | FAILED tại t=320, 98/558 đã tới; không có xe sai lớp quan sát thực. |
| Không phục hồi được incident | FAILED theo recovery timeout t=780, 337/558 đã tới. |

Bốn fail-stop có đúng reason đăng ký trong receipt, giữ censored và rollback constraints. Không đưa bốn lượt vào bảng tác động hoàn thành. Invalid geometry, thiếu làn và transition cấm kiểm riêng. Nguồn `work/faults` và `work/visuals/verification.json`.
