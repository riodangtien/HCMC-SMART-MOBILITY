# Kiến trúc dữ liệu

| Lớp | Định nghĩa | Vị trí hoặc nguồn |
|---|---|---|
| `observed` | Quan sát thực địa được phép, kèm phạm vi và phương pháp | Lưu nguồn được duyệt ngoài Git; manifest ở `datasets/metadata` |
| `synthetic` | Tạo theo giả định hoặc fixture, không mô tả phép đo thật | `datasets/synthetic`, XML thử trong `simulation` |
| `simulated` | SUMO sinh từ input đã gắn nhãn | `outputs/<run-id>/`, có source manifest |
| `survey` | Phản hồi nghiên cứu người dùng theo giao thức duyệt | Kho tách biệt, truy cập theo quyền, mã ẩn danh |

Mỗi dataset ghi ID, lớp, phiên bản/checksum, giấy phép/quyền, nguồn, CRS/đơn vị nếu áp dụng và phép biến đổi. Edge/node/lane ID là khóa nối; snapshot ghi run/time/sequence và chất lượng dữ liệu. Tra cứu `datasets/metadata/smoke.json` để xem mẫu nhỏ.

Dữ liệu khảo sát không nối với ID demo hoặc hành trình gốc. Raw và processed không vào Git. Fixture GeoJSON thử I/O độc lập, tọa độ không đại diện TP.HCM hoặc network SUMO. [Tham chiếu](REFERENCES.md).
