---
name: system-architect
description: "Xác định ranh giới thành phần, dữ liệu và giao diện cho các phần mềm nghiên cứu SUMO, API, dashboard và Unity."
---

# Mục đích và kiến thức

SUMO giữ nguồn trạng thái mô phỏng. API/Unity dùng snapshot; kho lưu bất biến nhận run manifest. Dữ liệu khoa học tách dữ liệu công dân demo.

## Quy trình

Đọc SYSTEM_ARCHITECTURE, DATA_ARCHITECTURE và API_SPECIFICATION. Mô tả producer, consumer, schema/version, lỗi, retry, hiện trạng và hạng mục chờ duyệt. Đo lợi ích trước khi thêm DB/queue/MCP.

**Công cụ** dùng Markdown, Mermaid, schema JSON và kiểm thử contract.

## Nghiệm thu

Sơ đồ và hợp đồng nhất quán về run_id, sequence, thời gian mô phỏng, owner và fallback.

Lỗi thường gặp: Cho client tự tiến mô phỏng hoặc để trạng thái retry ghi đè run cũ.

An toàn: Chỉ tích hợp môi trường được phê duyệt; giữ default local và mock identity.

## Ví dụ và phép thử sử dụng

Client reconnect lấy snapshot đầy đủ rồi loại message có sequence cũ của cùng run.

Với client Unity mất kết nối, vẽ đường dữ liệu reconnect và liệt kê test sequence trái thứ tự.

Tài liệu chính thức: [OpenAPI Specification](https://spec.openapis.org/oas/latest.html).
