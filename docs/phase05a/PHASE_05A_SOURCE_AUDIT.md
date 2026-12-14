# Kiểm toán nguồn thiết kế Phase 05A

## Nhận diện phiên bản

Tìm theo tên trong Downloads, thư mục đề tài trên Desktop và workspace Codex. Không tìm thấy bản có hậu tố (1) và (2). Hai bản dưới đây khớp SHA-256 đã nghiệm thu ở 03D.5–04. Hai bản đề cương cùng tên ở Downloads và Desktop trùng từng byte. Hồ sơ đề cương theo mẫu GenAI trong Downloads là tài liệu khác, không dùng thay đề cương đã xác minh.

| Nguồn | Tệp xác minh | Lần sửa theo giờ địa phương | SHA-256 |
|---|---|---|---|
| BC | Downloads/DeTai_NCKH_SV_HeSinhThai_GiaoThongThongMinh_VNeID_AI_DigitalTwin.docx | 27/11/2026 20:38:54 | `ed1d6ced19fcdffeef14cd5f0093a153e4b34a1485d6dff6e732b4af7a5c1dfe` |
| ĐC | Desktop/detai_1/01_De_cuong_NCKH_Giao_thong_thong_minh.docx | 09/12/2026 19:49:50 | `ec68cab09c9dae7a5ea9a1744b2e622aa0349d96dea64273ab50814710177077` |

Ma trận dùng chỉ mục văn bản trích từ OOXML của hai nguồn đã kiểm. Chương 5 nằm từ P674 đến P864, Phụ lục C tương ứng P1026–P1052. Phần lớn hình Chương 5 là khung chờ với mô tả, hướng nhìn, màu và mục đích, còn Hình 5.17 có nội dung nhúng. Prompt Phụ lục C là tham chiếu mỹ thuật. Không thực thi yêu cầu sửa tài liệu hoặc sử dụng số mô phỏng như số quan sát.

## Phát hiện và phạm vi

| Nội dung | Trạng thái lúc tiếp nhận | Hành động 05A |
|---|---|---|
| Bảng 5.1 màu, V/C và P0–P4 | Có đặc tả, chưa có token dùng chung | Tách màu gốc, màu biểu diễn và cặp nền/chữ qua contrast |
| Bảng 5.2 chữ | Có quy chuẩn, Be Vietnam Pro có trên máy, Roboto Mono chưa thấy trong thư mục font đã kiểm | Bundled cả hai họ từ nguồn OFL để Preview chạy offline |
| Hình 5.16 | 48 vị trí, mô tả 33 danh từ cụ thể | Giữ 33 nguồn và đề xuất 15 bổ sung có nhãn riêng |
| 5 Dashboard và 10 màn hình | Roadmap và data projections Phase 04 có sẵn | Lập catalog thiết kế và map phạm vi API, chưa dựng màn hình sản phẩm |
| Quyền riêng tư, khoa học | Mock consent, replay, chất lượng và nguồn dữ liệu; không có mẫu người dùng thực được xác minh ở Phase này | Copy tách MOCK, DEMO, không khả dụng và clip khoa học |
| Figma | Phiên làm việc không có công cụ Figma khả dụng | Giao SVG, JSON và hướng dẫn ánh xạ variables. Không tạo tệp Figma |

ĐC yêu cầu sản phẩm thiết kế và kiểm thử người dùng. Hình 5.24–5.25 và mục 5.9 cung cấp persona, Design Thinking, hai vòng lặp và tác vụ để thiết kế. Anh Minh, chị Lan, bác Hùng và Ngọc là persona tham chiếu. Các con số khảo sát, SUS 81,4, n=40 và hiệu quả giao thông trong nguồn là số liệu mô phỏng hoặc chưa có chứng cứ thực địa độc lập trong phase này. Việc tuyển người dùng, phát hành bổ sung 15 icon, quy trình hỗ trợ ngoài prototype và thi công 15 giao diện chờ duyệt riêng.

Đối chiếu [hợp đồng](../../reports/phase03g/UNIFIED_DATA_CONTRACT.md), [API](../../reports/phase04/API_SPECIFICATION.md), [nghiệm thu Windows](../../reports/phase04/PHASE_04_FINAL_ACCEPTANCE_REPORT.md), [kiến trúc hiệu chỉnh](../../reports/phase03d5/REVISED_SYSTEM_ARCHITECTURE.md) và [RTM](../../reports/phase03d5/RESEARCH_REQUIREMENTS_TRACEABILITY.csv).
