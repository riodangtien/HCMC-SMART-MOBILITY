# Kết quả pilot tích hợp

| Nhóm | Kết quả kiểm tra |
|---|---|
| Văn Thánh V2, low, seed 95321 | S0, S1-SINGLE, S2 R3-H15, S2 R2 và S2 D3 hoàn tất. |
| Fixture peak, seed 95321 | S0, S1, S2, S3-off, S3 hoàn tất đến 2.200 giây. |
| Gate đầu vào | Sai model, sai network và V2-S3 đều BLOCKED trước bước đầu. |
| Lỗi controller | Gây lỗi t=350, FAILED với checkpoint xác nhận cuối 349. |
| Hủy và khôi phục | Hủy S3 khi đang chạy, CANCELLED tại t=5. Sau đó seed 95322 hoàn tất với run ID mới. |
| Tái lập | Seed 95321 S3 chạy lại. Trip CSV, network series, scientific summary và group KPI có cùng SHA. |
| Replay và export | 03F.2 v1, routing v3, departure v4 và unified v1 đã đọc qua verifier; ZIP một-run qua CRC. |

Fixture seed 95321 hoàn tất 558/558 ở S0, S2 và S3. Person-delay cận dưới khoảng 90.407 / 66.147 / 64.139 person-s. Đây là smoke của cấu hình và cơ chế, không dùng làm ước lượng hiệu quả ngoài pilot. Phân tích 03F.2 theo seed đánh giá có cả bất lợi. Batch H15 nằm ở báo cáo riêng. Lượt thử phát triển đầu tiên gặp lỗi kiểu dữ liệu KPI dạng mảng ở S0/S1; đã sửa adapter và chạy lại đầy đủ.
