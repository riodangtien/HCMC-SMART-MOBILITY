# Final holdout mới

| Run | Profile | Tải | H5 tám mô hình | H15 tám mô hình |
|---|---|---:|---:|---:|
| `phase03c-26101` | offpeak | 5.000 | 1.340 | 982 |
| `phase03c-6103` | afternoon | 2.500 | 968 | 632 |
| `phase03c-6104` | dense | 2.500 | 101 | 0 |
| `phase03c-coverage-6201` | morning | 2.500 | 858 | 550 |
| `phase03c-coverage-26202` | offpeak | 5.000 | 1.288 | 910 |

Các seed được đối soát cùng run ID và hash nhu cầu. Kiểm tra chia bằng danh sách run, với thứ tự thời gian giữ trong từng run và nhãn đúng khoảng t+h. Các run test đã công bố từ Phase 03AB nằm trong danh sách loại khỏi V2. Dữ liệu AB và báo cáo lịch sử vẫn dùng được cho đối chiếu riêng.

Entrypoint train chỉ đọc phần train/validation để fit và chọn, sau đó đóng registry `7209a8cd27fc5d00395d8ee0f1226ff2d74880e6d5c124815ed23446f9545b8d`. Entrypoint scoring kiểm tra registry, checksum artifact và metadata, rồi mới đọc holdout. Lần chấm đầu đã tạo hai bảng chính nhưng dừng ở export clock subgroup do dtype float trên validation. Chạy lại cùng registry sau khi sửa ép kiểu cột trong báo cáo, giữ log lỗi và dự đoán đóng băng. Không refit.

Coverage H15 mất run dense trên tập tám mô hình do mốc bắt đầu chung cần lịch sử đến 30 phút. Tập năm baseline vẫn có 9.937 khóa H15 ở run này. [So sánh mô hình](ADVANCED_MODEL_COMPARISON.md) · [Bằng chứng](EVIDENCE_INDEX.md)
