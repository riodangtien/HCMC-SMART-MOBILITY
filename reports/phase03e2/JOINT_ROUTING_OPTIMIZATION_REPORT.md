# Phân rã route và departure

| Arm | Tuyến | Giờ | Điều kiện |
|---|---|---|---|
| D0 | Gốc | Gốc | Đối chứng, định lượng ETA trước chuyến vẫn thực hiện |
| D1 | Có thể đổi | Gốc | Cùng OD, lane/vClass/guard hợp lệ và opt-in |
| D2 | Gốc | Có thể đổi | Trong cửa sổ, giữ cả stops và thuộc tính |
| D3 | Có thể đổi | Có thể đổi | Chấm đồng thời các cặp giờ/tuyến |
| D4 | Gồm D3 và forecast | Gồm D3 và forecast | BLOCKED trong pilot do nguồn forecast trước chuyến không đủ |

D1 − D0 đo khác biệt chính sách chỉ định tuyến. D2 − D0 đo chỉ đổi giờ. D3 − D0 báo hiệu ứng kết hợp; D3 − D1 và D3 − D2 báo giá trị thêm có điều kiện. Chênh tương tác có thể tính từ bốn arm trong cùng seed, không suy bằng cách cộng hai kết quả từ seed/mạng khác. Nhóm không dời giờ vẫn có thể đồng thuận đổi tuyến ở D1/D3 nếu lớp và stops cho phép. Phân tích cho từng mạng và signal policy.

Cặp S1 một nút nếu vượt gate xác nhận tích hợp trong phạm vi site 2146838337. Không quy hiệu quả kết hợp thành hiệu quả của riêng tuyến, giờ hay đèn.
