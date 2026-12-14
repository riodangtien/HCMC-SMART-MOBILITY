# Điều kiện mở DPLA

**Văn Thánh V2 BLOCKED.** Đọc tĩnh mạng SUMO có 1.942 cạnh directed, 216 cạnh có ít nhất 3 làn cho passenger. Đây là kiểm thô cạnh, chưa xác nhận corridor hợp lệ, lane continuity, weaving, loại xe trên làn, capacity, hiện trạng hoặc điều kiện tín hiệu. Giữ 0 trục được nghiệm thu DPLA. AIM-13 V/C 24h blocked. HistGB H15 hiện dự báo speed, không cung cấp V/C.

| Điều kiện tham chiếu | Trạng thái |
|---|---|
| ≥3 làn/chiều, làn sát dải phân cách có safety qua đoạn | Chưa đủ bằng chứng, cần inventory theo trục và kiểm topology. |
| V/C H15 >0,85 và tỷ lệ người P0–P2 ≥12% | Chưa có capacity/occupancy/coverage hợp lệ cùng hướng và cửa sổ. Không suy từ speed hoặc cluster. |
| Làn không sự cố/thi công, warning 180 s, clearing, return | Cần FSM mô phỏng riêng, watchdog, abort và test stale/cancel. |
| Dừng khi V/C <0,70 hoặc tỷ lệ <8% liên tục 10 phút | GVHD cần chốt phạm vi 10 phút và precedence với mất dữ liệu/sự cố. |
| Không gây hại nhóm không ưu tiên | Biên non-inferiority và các run S3–S2/S3–S0 chưa được duyệt hoặc chạy. |

Đã đối chiếu BC `3.5.3 và ảnh Sơ đồ 3.6. Fixture đề xuất có capacity synthetic riêng, khóa giả định và scope, không tái diễn giải như giá trị thực địa.
