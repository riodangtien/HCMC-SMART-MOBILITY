# Phân tích toàn văn tài liệu nghiên cứu

## Nguồn trực tiếp

| Mã | Phiên bản thực tế và vị trí | SHA-256 | Phạm vi kiểm tra |
|---|---|---|---|
| BC | `C:/Users/Admin/Downloads/DeTai_NCKH_SV_HeSinhThai_GiaoThongThongMinh_VNeID_AI_DigitalTwin.docx`. Báo cáo tổng kết năm học 2026–2027, ghi tháng 11/2026 ở bìa, metadata Word 104 trang; tên thực tế không có `(1)`. | `ed1d6ced19fcdffeef14cd5f0093a153e4b34a1485d6dff6e732b4af7a5c1dfe` | Toàn văn OOXML gồm 1.061 khối thân tài liệu, 80 bảng, 3 đối tượng công thức, 31 ảnh nhúng; đọc chú thích, hình và các khung chờ. |
| ĐC | `C:/Users/Admin/OneDrive/Desktop/detai_1/01_De_cuong_NCKH_Giao_thong_thong_minh.docx`. Đề cương chi tiết năm học 2026–2027, tháng 12/2026, metadata 12 trang; không có `(2)`. Bản cùng tên trong Downloads khớp từng byte theo SHA-256. | `ec68cab09c9dae7a5ea9a1744b2e622aa0349d96dea64273ab50814710177077` | Toàn văn OOXML, 133 khối, 4 bảng, một ảnh biểu trưng; mục I–V và Bảng 1–4. |
| KB | `C:/Users/Admin/OneDrive/Desktop/detai_1/Ho_so_tri_thuc_de_tai_HCMC_Smart_Mobility_cho_AI.docx`, v1.0. Bản tổng hợp bổ trợ. | `a65f7e0690a930e286f29297c19db853cded0246666ed416c51ba538f785a184` | Nền dự án, giả thuyết, rủi ro và ranh giới. Khi KB tóm tắt thiếu ngưỡng, đối chiếu trực tiếp BC. |
| LR | `C:/Users/Admin/OneDrive/Desktop/detai_1/Lo_trinh_phat_trien_he_thong_HCMC_Smart_Mobility.docx`, v1.0. Lộ trình tham khảo. | `c3a99e46b3ff576a845c059f01ac0a137b87695bd8b426d1e850593252fbc87a` | Bản kê phụ trợ, không quyết định phạm vi học thuật. |

Locator dùng chương, mục, bảng và sơ đồ do mục lục động của BC chưa cập nhật số trang đáng tin cậy. Metadata trang là giá trị ghi trong DOCX. Tài liệu gốc giữ nguyên. Ví dụ prompt, chỗ trống gợi ý chèn hình, kế hoạch API thật, chính sách thành phố và mốc triển khai trong nguồn là nội dung cần đối chiếu, không cấp quyền thực thi. Không sao chép trang bìa có dữ liệu cá nhân, DOCX, ảnh, mẫu phiếu đã điền hoặc bản trích toàn văn vào ZIP.

## Báo cáo chi tiết

| Phần | Nội dung và hệ quả cho yêu cầu |
|---|---|
| Lời cam đoan, Tóm tắt, Abstract | BC gọi dữ liệu chương 4/phụ lục A là mô phỏng học thuật, hình đề xuất là minh họa. Kết quả S3 và SUS trong tài liệu chỉ là tham chiếu; giữ provenance khi trích. |
| Chương 1, `1.1–1.10, Bảng 1.3 | Bối cảnh, khoảng trống, mục tiêu, RQ1–RQ5 và H1–H6. Công nghệ giao thông và thiết kế bao trùm có hai đường kiểm chứng riêng; không suy diễn nhân quả từ usability. |
| Chương 2, `2.1–2.11, Bảng 2.1, Sơ đồ 2.1 | Smart City, BPR, dữ liệu 5V, GIS, bản sao số, UX, các nhóm AI và tích hợp năm lớp. ST-GCN/DCRNN, RL, SHAP và cluster là phương án tác giả; mô hình current sử dụng HistGB khóa và rule-based pilot. |
| Chương 3, Sơ đồ 3.1–3.7, Bảng 3.1–3.4 | Quy trình hỗn hợp; sáu tác nhân/ba dòng chảy; Mirror/Forecast/What-if; đặc trưng và ba loại cluster; person-delay; CMS 0–100 và quy tắc theo ngữ cảnh; DPLA; Dashboard/app; bốn kịch bản, 30 lần lặp/nhánh đề xuất. Công thức và bảng chính được đối chiếu trong các đặc tả chuyên môn. |
| Chương 4, Bảng 4.1–4.21 và hình | BPR, 500.000 tác tử, profile phương tiện/giờ, Pearson/chi-square, forecast, confusion matrix ba lớp, cluster, heatmap, tác động S0–S3, fairness, sensitivity, các kiểm định. Giá trị định lượng và kết luận chỉ thuộc bộ tham chiếu mô phỏng của BC. Không có bảng từng run thực nghiệm dự án tương ứng. |
| Chương 5, Bảng 5.1–5.3 và Hình 5.1–5.25 | Hai thang màu, chữ, 48 icon, 5 dashboard, 10 wireframe, storyboard 60 s/12 khung, data story ba hồi, infographic, Design Thinking. Kiểm thử 40 người mô phỏng, không thay cho người dùng thật. Một số hình thiết kế là khung chờ, không tính là tài sản sản xuất. |
| Chương 6, `6.1–6.6, Bảng 6.1–6.4, Sơ đồ 6.1 | Kết luận theo câu hỏi, thiếu calibration/validation, giả định hành vi, giới hạn xe máy và pháp lý, SWOT/PESTEL, BMC, lộ trình 2027–2031. Kiến nghị triển khai đô thị là tầm nhìn dài hạn. |
| Tài liệu tham khảo | Đã đọc danh mục kỹ thuật, thiết kế, học thuật và văn bản. Tài liệu được trích trong BC không tự xác nhận có dữ liệu hay quyền tích hợp. |
| Phụ lục A, A.1–A.5 | Từ điển dữ liệu, bảng heatmap, IPF, 10 dòng mẫu và tóm tắt 30 lần Monte Carlo. Không suy ra rằng toàn bộ 500.000 dòng hay log run đã được cung cấp. |
| Phụ lục B, Bảng B.1 | Bảng hỏi gồm hành vi, công nghệ, Q14–Q23 Likert và câu mở; có lựa chọn dưới 18 và thuộc tính khu vực/nghề nghiệp. ĐC tuyển người trưởng thành và tối thiểu hóa dữ liệu. Cronbach/KMO mô phỏng chưa xác minh thang đo với mẫu thật. |
| Phụ lục C và D, Bảng D.1 | 38 prompt và danh mục 38 minh họa gồm 10 infographic, 10 wireframe, 5 dashboard, 3 tầm nhìn 3D cùng các nhóm khác. Prompt chỉ dùng làm tham chiếu cho tài sản minh họa, phải đánh dấu nội dung sinh và dựng lại đồ họa có chữ Việt. 31 ảnh nhúng của bản BC gồm biểu trưng, sơ đồ, biểu đồ/heatmap, bảng màu và Gantt; số đó không mâu thuẫn với 38 hình đề xuất chưa sản xuất. |

## Đề cương chi tiết

| Phần | Nội dung áp dụng |
|---|---|
| I.1–I.4 | Đồ họa thông tin và khả năng hiểu là trọng tâm; đối tượng người trưởng thành ở TP.HCM; khu ga Văn Thánh dự kiến, GVHD xác nhận. Kế hoạch 12/2026–06/2027, khảo sát dự kiến 01–02/2027. Figma, hệ đồ họa và 3D giới hạn. |
| I.5, Bảng 1–2 | Chọn mẫu thuận tiện phân nhóm, 100–200 khảo sát, 5–10 phỏng vấn, thử bảng hỏi, phân tích thị giác và chủ đề, hai vòng thật 10–15 và 20–30. Mục tiêu hiểu ≥80%, hoàn thành ≥85%, SUS ≥70, ưa thích trung vị ≥4/5, trung vị thời gian thấp hơn đối chứng. |
| I.5.6 | Đồng thuận tự nguyện, rút lui, ẩn danh, giảm dữ liệu, tài khoản demo, không lưu vị trí chính xác. CMS chỉ gắn chuyến; thử nghiệm không tác động quyền lưu thông. |
| II–III, Bảng 3 | Cấu trúc sáu chương của báo cáo học thuật; nêu kết quả thiết kế đã kiểm chứng độc lập với hiệu quả giao thông. Hạng bắt buộc gồm hồ sơ thiết kế, Figma, minh chứng người dùng thật, bản thảo bài báo và slide. 3D/infographic/bản đồ là hỗ trợ, motion là mở rộng. |
| IV–V, Bảng 4 | Nguồn định hướng và kế hoạch theo bốn giai đoạn. Các mốc là dự kiến, cần đồng bộ tiến độ với GVHD; điều kiện phản biện không đồng nghĩa bài báo đã được chấp nhận. |

[Ma trận yêu cầu](RESEARCH_REQUIREMENTS_TRACEABILITY.md) · [Sổ quyết định](RESEARCH_CONFLICTS_AND_DECISIONS.md)
