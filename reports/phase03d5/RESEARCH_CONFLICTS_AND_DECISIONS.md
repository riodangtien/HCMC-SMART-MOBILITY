# Sổ mâu thuẫn và quyết định nghiên cứu

| Mã | Mâu thuẫn / khoảng trống và nguồn | Phương án làm việc | Người chốt / cổng |
|---|---|---|---|
| D5-01 | ĐC I.4, Bảng 3 giới hạn Figma và 3D mẫu; BC Ch.3–6 mô tả hệ sinh thái rộng | Hai track, sản phẩm ĐC là cam kết học thuật, prototype tích hợp là bằng chứng kỹ thuật riêng | GVHD xác nhận phạm vi trước nghiệm thu 05A/B |
| D5-02 | BC `3.3, 4.1 và A.3 dùng BPR, 12 khu vực, 120 nút, 48 trục, 500.000 tác tử. ĐC I.4.2 dùng Văn Thánh dự kiến | Tạm dùng Văn Thánh SUMO vi mô, lưu giới hạn so sánh; BPR là đối chứng riêng nếu có dữ liệu | GVHD và GIS trước chốt vùng v3 |
| D5-03 | BC Bảng 4.3 và `5.9 có 1.200/40 mô phỏng; ĐC I.3.2, I.5.5 yêu cầu 100–200, 5–10 phỏng vấn, hai vòng thật | Dùng cỡ mẫu và điều kiện ĐC; số BC chỉ tham chiếu | GVHD duyệt tuyển mẫu và ethics trước Track A thu thật |
| D5-04 | ĐC Bảng 2 SUS ≥70, BC H6 ≥75 và chấp nhận ≥50% | ≥70 là mục tiêu ĐC; ≥75 mục tiêu nâng cao đề xuất. Đo acceptance riêng trên người thấy gợi ý, phân biệt ý định và hành vi | GVHD khóa đầu ra chính/phụ trước vòng 2 |
| D5-05 | BC `3.3 H15/H30/H60 và ST-GCN chính; Phase 03C H5/H15 dùng HistGB | Giữ registry, H30 feasibility, H60 cần run dài/đủ hỗ trợ; không đổi dựa trên test hiện tại | Nhóm AI chốt cohort và gate trước huấn luyện mới |
| D5-06 | BC Bảng 4.10 dùng 3 lớp; Bảng 5.1 dùng 4 mức V/C; UNKNOWN còn cần trạng thái dữ liệu | Tách nhãn ML, token bản đồ và trạng thái chất lượng. Không ép ánh xạ 1–1 | GVHD + thiết kế + AI chốt schema trước 03G/05A |
| D5-07 | BC `3.6 gọi bốn cấp ưu tiên, Bảng 5.1/3.3 có P0–P4 | Dùng năm giá trị enum ở đặc tả; bốn mức có ưu tiên và P4 thông thường, tách thang giao thông | GVHD xác nhận thuật ngữ, nhóm UX test |
| D5-08 | Sơ đồ 3.5 dùng thang 100 với P1 ≥70, P2 50–69, P3 30–49, P4 <30; Bảng 3.3 có P0 và override theo bối cảnh | Giữ cả hai nguồn; chốt thứ tự ưu tiên giữa ma trận/ngưỡng, số lẻ, missing và P0 riêng; chưa đưa vào engine | GVHD + nhóm mô phỏng trước 03F |
| D5-09 | BC Bảng 3.2 dùng AHP từ 8 chuyên gia giả định, nêu e-ID/y tế/camera; ĐC I.5.6 chỉ demo | Gắn cờ synthetic, không tham vấn giả hoặc kết nối thực; duyệt quyền tiếp cận độc lập điện thoại; fairness theo nhóm không linh hoạt | GVHD trước policy 03F |
| D5-10 | BC `3.5.3/Sơ đồ 3.6 điều kiện tắt chưa rõ 10 phút áp cho toàn phép OR hay chỉ tỷ lệ; mưa/ngập và đảo chiều đề cập ở các phần khác | Viết hai cách đọc cần chọn; chốt clock, stale/no data, safety, cảnh báo 180 s hai chiều và không đưa đảo chiều vào scope mặc định | Nhóm kỹ thuật + GVHD trước DPLA |
| D5-11 | BC H5 và Bảng 3.4 yêu cầu nhóm không ưu tiên không xấu; Bảng 4.18 đo S3–S2, Bảng 3.4 nói với S0 | In cả S3–S2 và S3–S0 đúng mục đích; chốt biên delta không thua kém trước thu dữ liệu | GVHD trước Phase 08 |
| D5-12 | BC `3.8.3 forecast test 20%, DM và ANOVA; Phase 03C giữ run-disjoint final holdout nhỏ, 03D năm case dị tải | Khóa split/horizon cùng khóa, thống kê mô tả hiện tại, power theo seed và định nghĩa test trước lần đánh giá độc lập | Phương pháp/GVHD trước 08 |
| D5-13 | BC Bảng 4.20 mốc tham gia 10–80%, base 60% và acceptance 58,6%; yêu cầu audit 0–100% | Đăng ký mốc 0–100%, đổi participation và compliance độc lập; mức BC là giả định/benchmark, không là số thật | Kế hoạch 08 sau pilot |
| D5-14 | BC App `5.5 đề xuất xác minh VNeID và ảnh hiện trường làm mờ; ĐC I.5.6 chỉ giả lập, không định danh/vị trí chính xác | Mock tên, không thương hiệu nhà nước; ảnh/sự cố demo tổng hợp, không lưu ảnh người/biển số hoặc vị trí thật | GVHD trước 05B và backend |
| D5-15 | BC WCAG 2.1 AA, P0 1 Hz và Phụ lục B có mục dưới 18; ĐC WCAG 2.2 và đối tượng trưởng thành | Mục tiêu WCAG 2.2 AA; dùng chỉ báo P0 tĩnh mặc định; tuyển ≥18, khảo sát ẩn danh, không chụp lúc lái | GVHD/UX trước tuyển mẫu và freeze token |
| D5-16 | BC `4.7 ghi 19,9% từ 40,5–32,4 đã làm tròn, tính trực tiếp từ hai số là 20%; chưa có log từng run BC | Giữ nguyên con số gốc khi trích, công khai sai số làm tròn và lấy microdata hoặc log nếu yêu cầu tái tính | Nhóm nghiên cứu trước xuất bản |
| D5-17 | BC quy mô city-wide và mục tiêu ứng dụng thật Ch.6, đề cương yêu cầu mẫu, 03D chỉ một site | Giữ địa bàn PROVISIONAL; không diễn giải pilot là hiệu quả thành phố. Cổng 03E.0 mỗi site độc lập | GVHD và nhóm GIS |
| D5-18 | BC Bảng 3.4 báo tốc độ theo xe-km; hiện S0/S1 có network speed theo định nghĩa SUMO | Chuẩn hóa mẫu số và window, giữ cả định nghĩa/đơn vị trước H2. Không so số khác metric như cùng chỉ số | Nhóm khoa học dữ liệu |

## Đối chiếu Phase 03F.2

D5-08/09 giữ CMS variants và P0 synthetic độc lập, không chốt precedence hay weights. D5-10 lưu hai quy tắc OR-held và ratio-held. Pilot giữ warning 180 giây hai lần, clearing thụ động, cập nhật permission dưới gate. V/C H15 theo lịch synthetic, capacity không hiệu chỉnh. D5-11 báo S3–S2 và S3–S0, kể cả seed làm xấu nhóm không ưu tiên. Không xác nhận H5 hay non-inferiority. [Quyết định mốc](../phase03f2/DPLA_POLICY_REGISTRY.md)
