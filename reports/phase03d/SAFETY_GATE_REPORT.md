# Safety Gate và state machine

| Ràng buộc | Văn Thánh pilot | Fixture độc lập |
|---|---|---|
| Xanh min/max | 24–48 s, bọc thời gian native 39 s | 10–26 s, native 20 s |
| Vàng | 6 s, native và khóa ghi | 3 s, native fixture |
| Toàn đỏ | N/A theo chương trình v2 | 2 s, native fixture và khóa ghi |
| Red-service gap cho movement | Tối đa 60 s, suy từ xanh tối đa + 2 vàng | Tối đa 36 s từ cycle bounds |
| Spillback | Chặn kéo dài vào downstream đầy, chặn đẩy sớm pha kế bị blocked trong khi hướng hiện tại còn tiếp nhận. Occupancy ≥70% hoặc đếm xe đạt storage proxy. | Cùng cơ chế, ngưỡng thử riêng |
| Đi bộ | N/A, không có controlled crossing trong pilot | N/A, fixture xe |

Thời lượng là ràng buộc tổng hợp riêng nút, không phải timing đã kiểm chứng hiện trường. Bound red service là khoảng cách cấp xanh, không bảo đảm từng phương tiện được xả trước 60 s. Gate không bỏ qua pha native hoặc cố chặn pha bắt buộc khi kiểm soát downstream đạt giới hạn. Tất cả đèn actual được ghi từng giây; chương trình/lamp hoặc thứ tự khác đăng ký, conflict, vi phạm duration hoặc mất kết nối dừng thí nghiệm.

Dữ liệu quá hạn, sai graph, mất detector, lỗi policy hoặc target không hợp lệ chuyển về lịch native, giữ clearance ngay cả khi lỗi xảy ra giữa hai pha. Phương án khôi phục theo thời gian đã trôi qua và pha tuần tự. Engine không gọi setPhase hay thay chuỗi lamps. Forecast unavailable, fallback, outlier hoặc ngoài miền chuyển sang quy tắc pressure cùng tham số. [Các lệnh TraCI](https://sumo.dlr.de/docs/TraCI/Change_Traffic_Lights_State.html) · [Kiểm thử](SIGNAL_SAFETY_TEST_REPORT.md)
