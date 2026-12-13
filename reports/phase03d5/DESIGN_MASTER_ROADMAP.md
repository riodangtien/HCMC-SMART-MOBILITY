# Track A và các điểm đồng bộ với Track B

Các mốc lịch theo ĐC Bảng 4 là dự kiến. Chỉ bắt đầu tuyển sau khi được GVHD duyệt địa bàn, công cụ và đồng thuận. Việc thiết kế tài liệu, tổng quan và threat review mock có thể tiến hành song song với audit kỹ thuật mà không thu người dùng.

| Mốc Track A | Đầu vào → việc → đầu ra | Điểm đồng bộ và cổng |
|---|---|---|
| 12/2026, khởi động | ĐC/BC, hiện trạng project → chốt đề cương, research questions, codebook, đạo đức, công cụ thử bảng hỏi | Đồng bộ danh mục KPI và data classes với 03E.0. GVHD duyệt quyền và địa bàn, không đổi đề cương. |
| 01–02/2027, nghiên cứu thực trạng | Điền dã, phân tích thị giác, khảo sát 100–200 và phỏng vấn 5–10 → dữ liệu thật ẩn danh, nhóm nhu cầu, persona/user journey | Map nhiệm vụ và pain points vào feature flags, ghi điều kiện nếu không có dữ liệu traffic quan sát. |
| 05A, concept/Visual Identity | Design Thinking, moodboard, art direction, hệ màu, chữ, 48 icon tham chiếu, component state và báo cáo contrast | Freeze tokens v1 sau review, đồng bộ JSON/schema names của 03G/04. Moodboard minh họa đánh dấu, không là KPI. |
| 05B, Figma UX/UI | Năm Dashboard, mười app, flow, error/empty/offline và bàn giao Dev; vòng 1 10–15 để sửa | Figma có clickable flow, trace ID và data fixture. Track B chỉ triển khai UI chức năng theo library và findings, không theo ảnh mẫu đơn lẻ. |
| 03–04/2027, vòng 2 dự kiến | Vòng 2 20–30, A/B cân bằng, khóa criteria, findings và chỉnh sửa có version | Toàn bộ scenario UI dùng chính datasets hoặc fixtures gắn nhãn; có thể UX test Figma trước full stack nếu đồng bộ task. |
| 05–06/2027, hoàn thiện dự kiến | Báo cáo, prototype, tài sản, bản thảo bài báo, slide, infographic/3D hỗ trợ; motion nếu đủ | Chốt bản sản phẩm, evidence và điểm tương thích. Công bố usability và traffic simulation tách biệt. |

Đối chiếu mỗi sprint theo interface giữa ảnh/flow và trường thực. Nhóm thiết kế chịu trách nhiệm token, variants, văn bản dễ hiểu, prototype task và research record. Nhóm kỹ thuật chịu hợp đồng data và tính đúng của trạng thái. GVHD xác nhận tiêu chí học thuật. [Roadmap kỹ thuật](REVISED_MASTER_ROADMAP.md)
