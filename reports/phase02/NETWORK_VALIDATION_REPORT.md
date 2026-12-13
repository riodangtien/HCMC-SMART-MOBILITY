# Kiểm tra mạng SUMO

**PASS cho nguyên mẫu tổng hợp.** Network v2 tạo bằng SUMO netconvert 1.29.0 có SHA-256 `76ec65afc81fc219875c07853e5c5fbd0e2a330b76f24088c1f25fb2f5392dd5`. Lặp dựng hai thư mục độc lập từ cùng XML cho cùng hash. Header do netconvert sinh chứa timestamp/đường dẫn máy được loại khỏi tệp network chuẩn hóa; không đổi phần tử mạng.

| Phép kiểm | Kết quả |
|---|---|
| Liên thông/kích thước/tốc độ | 1.016/1.016 nút cùng cụm liên thông yếu, 1.942 cạnh hướng hợp lệ, 130 nút bậc 1, không có lỗi cấu trúc trong bộ kiểm |
| Một chiều/đa chiều | 526 cạnh đối chiếu theo tag một chiều và hình học/thứ tự node. 0 cạnh ngược không được phép. 11 cạnh ngược hợp lệ chỉ cho phép mode được OSM miễn như xe máy. 4 cạnh có tag hai chiều tường minh. |
| Khác mức | 0 node nội bộ chung thuộc các way có lớp khác nhau theo heuristic theo tag. Kết quả này không kiểm chứng hết cầu vượt/hầm và tag vắng. |
| Tín hiệu | 52 chương trình cố định, 157 pha. Không thấy cặp đèn xanh bảo vệ `G/G` có xung đột trong ma trận `foes` của SUMO. Luồng `g` được mô hình hóa theo quyền nhường. |
| Detector | 77 detector E2 trên làn hợp lệ, vùng phủ tối đa 60 m trước nút. Lưu lượng toàn nút dùng số rời cạnh normal của SUMO. |
| Route | Kiểm tra hướng nối, từng class và mỗi movement đã chọn. Xử lý tuyến lỗi bằng kiểm thử. |
| Rẽ OSM | netconvert ghi 9 quan hệ bị bỏ qua hoặc không xác định theo log. Tất cả chặn lại ở tầng phát sinh tuyến dùng `route-guards.json`. Không có ID bỏ qua nào chưa mã hóa trong phép thử. |

Guard bảo thủ áp dụng theo chuỗi way hoặc via-node cho mọi thời điểm và loại xe, kể cả ràng buộc conditional và một số ngoại lệ. Điều này có thể hạn chế quá mức nhu cầu và không thay thế việc khảo sát. Audit lần đầu phát hiện các cảnh báo hướng, sau đó đối chiếu ngoại lệ theo class và node đầu/cuối vòng xoay. Chương trình tín hiệu do netconvert tạo, chưa có thời lượng quan sát. Headless đã chạy, GUI tương tác chưa mở trong đợt này.

Bằng chứng: `validation.json`, `route-guards.json`, `netconvert.log`, mạng và các manifest. [SUMO PlainXML](https://eclipse.dev/sumo/docs/Networks/PlainXML.html).
