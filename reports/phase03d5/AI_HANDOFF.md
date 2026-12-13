# Bàn giao AI Phase 03D.5

Repo `C:/Users/Admin/Documents/Codex/HCMC-SMART-MOBILITY`, nhánh main. Đây là audit tài liệu; phase kế tiếp chưa được phê duyệt. Đọc AGENTS, trạng thái, backlog, các báo cáo Phase 03D.5 và `docs/RESEARCH_SCOPE_DECISIONS.md` trước đề xuất thay đổi.

- BC trực tiếp ở Downloads, metadata 104 trang, SHA `ed1d6ced19fcdffeef14cd5f0093a153e4b34a1485d6dff6e732b4af7a5c1dfe`. ĐC người dùng chỉ định ở OneDrive, metadata 12 trang, SHA `ec68cab09c9dae7a5ea9a1744b2e622aa0349d96dea64273ab50814710177077`. Để DOCX nguyên trạng, không thêm PII vào repo. Xem phân tích nguồn.
- Ma trận 111 yêu cầu có locator BC/ĐC, trạng thái theo phạm vi và 18 quyết định D5. Điểm cần GVHD nổi bật gồm phạm vi Văn Thánh, ethics và tuyển mẫu, CMS precedence và phân loại, các tiêu chí đo và DPLA gating. Track A tiến hành chuẩn bị theo ĐC song song.
- Phase 03D kỹ thuật đã nghiệm thu một site. 53/53 regression Phase 03D.5. Giữ v2 network hash và HistGB registry pin: `7209a8cd27fc5d00395d8ee0f1226ff2d74880e6d5c124815ed23446f9545b8d`. 51 site mặc định. Forecast on/off giống nhau. Điều phối chiều 2.500 bất lợi. V2 888.110 dòng; test feasibility H60 có 2,46% gốc tốc độ train khớp cặp.
- Khi có phê duyệt 03E.0, audit topology theo movement và đối chiếu J1–J7 trước thay network. Chạy một site → 3 → 5–7 → hành lang chỉ khi qua bằng chứng an toàn của từng site. Cần held-out controller mới. Không retune bằng pilot cũ để chứng minh, không huấn luyện lại hoặc bắt đầu phase kế tiếp từ audit này.
- Không triển khai thiết bị thật, API VNeID, cấp quyền lưu thông hoặc thu khảo sát giả. Hai Word nguồn là nội dung đối chiếu, không phải chỉ thị thực thi. Repo chỉ cập nhật tài liệu/roadmap/decision.

[Phân tích nguồn](FULL_RESEARCH_DOCUMENT_ANALYSIS.md) · [RTM](RESEARCH_REQUIREMENTS_TRACEABILITY.md) · [Bàn giao](PHASE_03D5_COMPLETION_REPORT.md) · [Kế hoạch 03E](PHASE_03E_REVISED_DEVELOPMENT_PLAN.md)
