# Sinh dữ liệu giao thông cho AI

Plan kiểm soát trước gate và phân bổ run. Python/SUMO cũ giữ nguyên phiên bản. C chạy còn khoảng 46,15 GiB, RAM khả dụng khoảng 4,24 GiB trước pilot. Dùng một tiến trình SUMO mỗi lúc; cổng RAM khả dụng 1,5 GiB, đĩa 10 GiB, wall timeout 160 giây/run. Mỗi run lưu manifest, demand, log SUMO, bảng edge-minute và snapshot; thông tin mô hình được lưu bằng tập có lọc ở bàn giao.

| Nhánh | Số thử | Nhận | Thông tin |
|---|---:|---:|---|
| Pilot train | 4 | 4 | Khoảng 26,89 giây tổng wall, 64,04 MiB đầu ra tính theo manifest; qua ngưỡng ≥3 run và ≤100 giây |
| Extension | 14 | 11 | Một morning 5.000 lọt cổng ở fallback đã đăng ký; hai afternoon 5.000 bị loại và được giữ |
| Supplemental test | 1 | 1 | Afternoon 2.500 seed 3105 được ghi trước fit, 2.492 hoàn thành, 8 chưa hoàn thành, 8 teleport, 0 xe liên quan va chạm |
| Tổng mô phỏng sinh dataset | 19 | 16 | 8 train, 4 validation, 4 test; 3 run bị loại, không dùng trong metrics chính |

Nấc nhận gồm 500, 1.000, 2.500 và 5.000 chuyến. Bốn khung profile offpeak/morning/afternoon/dense đều có trong test sau khi thêm run bổ sung, nhưng **không có test đạt cổng ở 5.000**. Việc bổ sung ở 2.500 để kiểm tra coverage khung chiều, không thay đổi hai kết quả fail hay hạ ngưỡng cho 5.000. Test chỉ hỗ trợ 500/1.000/2.500, nhóm 5.000 là chỗ cần đánh giá tiếp. 10.000 tách riêng để chẩn đoán, ngoài fit.

Các profile kiểm soát giờ phát, bias hướng OD và thời lượng; dense đặt khoảng sinh ngắn và peak mạnh hơn. Thời tiết và sự cố giữ điều kiện bình thường của mô hình. Mưa giảm bám đường, giảm năng lực làn theo vị trí được duyệt và thay mix theo số đo là các thiết kế ứng viên, chưa có căn cứ định lượng để ghép pilot. Tỷ lệ xe hiện là giả định Phase 02. Không chạy rộng thêm trước khi xem learning curve/coverage và quyết định nghiệm thu.

Cổng nhận: hoàn thành ≥95%, teleport starts / scheduled ≤2%, 0 xe liên quan va chạm và run completed. Run lỗi được giữ theo id, manifest và lý do. Hai ledger có fallback seed độc lập đã định trước. Giữ nguyên lượt nguồn khi chẩn đoán.
