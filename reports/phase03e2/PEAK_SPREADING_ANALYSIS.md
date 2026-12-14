# Nhu cầu, hàng chờ và đỉnh thứ cấp

Đếm theo bin 5 phút trên toàn cửa sổ. Đỉnh chính là bin có tải cao nhất. Đỉnh thứ cấp là cực đại cục bộ dương thứ hai theo thứ tự độ cao, ưu tiên thời điểm sớm khi bằng. Bin rỗng là 0 trong phép dò đỉnh. Hàng chờ dùng số xe dừng ở thời điểm đóng mỗi phút trên các cạnh được công bố, nên có thể bỏ qua đỉnh giữa mẫu. SUMO insertion phản ánh chèn xe thực tế, không đồng nhất với giờ đã lên lịch.

| Fixture seed / arm | Đỉnh lịch gốc → sau (chuyến/5 phút) | Đỉnh thứ cấp gốc → sau | Đỉnh hàng chờ mẫu (xe) |
|---|---:|---|---:|
| 86121 D0 | 171 → 171 | 12 → 12, tại t=4.500 s | 49 |
| 86121 D3 | 171 → 138 | 12 → 12, tại t=4.500 s | 48 |
| 86122 D0 | 178 → 178 | 12 → 12, tại t=3.300 s | 51 |
| 86122 D3 | 178 → 141 | 12 → 11, tại t=3.300 s | 44 |
| 86121 D3, p=c=100% | 171 → 145 | 12 → 17, dời từ 4.500 tới 3.900 s | 17 |

Mức p=c=100% hạ đỉnh so D0 nhưng tạo đỉnh thứ cấp lớn hơn. Đây là counterexample đối với cách chỉ nhìn đỉnh gốc. Cũng có trường hợp D2 seed 86122 hạ đỉnh dự kiến xuống 139, trong khi đỉnh hàng chờ mẫu tăng 51→52 xe. Trên V2 các arm không đổi giờ nên phân phối lịch như cũ.

Hạn mức dùng max(tải bin gốc, 85% peak gốc) khi xét đưa thêm một chuyến vào slot, theo thứ tự xếp lịch. Đây là quy tắc synthetic điều phối đề xuất, không phải V/C hay sức chứa đường. Biểu đồ `departure-peaks-and-queues.png` và bảng `peaks.csv`, `flow.csv`, `sampled-queues.csv` có run IDs, policy và seed để kiểm lại.
