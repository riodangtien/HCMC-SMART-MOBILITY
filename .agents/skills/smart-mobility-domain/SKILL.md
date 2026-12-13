---
name: smart-mobility-domain
description: "Phân tích yêu cầu giao thông đô thị HCMC Smart Mobility, nguồn gốc giả thuyết và giới hạn mô phỏng."
---

# Mục đích và kiến thức

Kết nối dữ liệu, dự báo, quyết định và truyền đạt. Điểm CMS gắn với hành trình giả lập. H1–H6 thuộc nhánh kỹ thuật; hiệu quả UX cần thiết kế kiểm chứng riêng.

## Quy trình

Đọc docs/RESEARCH_SCOPE_DECISIONS.md, PROJECT_OVERVIEW.md và PRODUCT_REQUIREMENTS.md. Gắn từng yêu cầu vào ĐC, KB, LR hoặc phê duyệt mới. Xác định đơn vị, tác nhân và mức thẩm quyền trước khi đề xuất thay đổi.

**Công cụ** dùng Markdown và tìm kiếm trong repo, dữ liệu mẫu theo metadata.

## Nghiệm thu

Đề xuất có nguồn, phạm vi mô phỏng và điều kiện xác nhận tiếp theo.

Lỗi thường gặp: Nhầm tham số quy mô BPR với đếm xe thật hoặc dùng điểm hành trình để xếp hạng công dân.

An toàn: Dùng vai trò giả lập. Giữ bất kỳ quyết định điều phối nào trong môi trường mô phỏng.

## Ví dụ và phép thử sử dụng

Một yêu cầu mở rộng từ Văn Thánh ra toàn thành phố được ghi là đề xuất, kèm điều kiện dữ liệu và mốc duyệt.

Đối chiếu một yêu cầu UX với RD-01 và RD-04 trong tài liệu phạm vi; đầu ra phải giữ hai ngưỡng SUS với nguồn riêng.

Tài liệu chính thức: [SUMO Scenario Guide](https://eclipse.dev/sumo/docs/Tutorials/ScenarioGuide.html).
