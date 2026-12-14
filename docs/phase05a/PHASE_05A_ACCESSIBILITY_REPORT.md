# Trợ năng trong Preview

Mục tiêu là WCAG 2.1 AA và yêu cầu an toàn Chương 5. Người đi xe máy và ô tô cần trạng thái đọc nhanh, chữ và hành động khóa khi chuyển động. Người đi công cộng cần phân biệt chặng, hướng và phương tiện. Người cao tuổi, người khuyết tật và người có khó khăn thị giác cần chữ phóng lớn, focus rõ, vùng chạm rộng, nội dung có thể đọc thành tiếng và nhãn thay thế màu.

| Kiểm tra | Kết quả trong Preview |
|---|---|
| 20 cặp chữ và 4 cặp focus/viền | 24/24 đạt ngưỡng tương ứng 4,5:1 và 3:1. Tối thiểu chữ 6,03:1, focus/viền 4,16:1 |
| CVD | Bộ chọn protanopia, deuteranopia, tritanopia. Nhịp nét, dấu ×, nhãn và hình cấp ưu tiên vẫn xuất hiện |
| Bàn phím | Tab vào skip link và Enter chuyển focus tới nội dung; native controls có nhãn và focus |
| 390 px ở 150% và 200% | Kiểm không phát sinh cuộn ngang cấp trang; bảng dữ liệu dài có vùng cuộn riêng |
| Vùng chạm | 48 pt là chuẩn native. Điều khiển chính và nhãn toggle ở Preview có chiều cao tối thiểu 48 CSS px theo thiết kế web |
| Reduce Motion | Kiểm cả công tắc trên trang và prefers-reduced-motion của Chromium |
| Làn khi đang lái | Chưa xác minh và đang chạy khóa tương tác; trạng thái dừng minh họa mở lại. P0 giữ tĩnh |
| Đọc thành tiếng | Máy kiểm chưa có giọng Việt cục bộ. Nút báo thiếu giọng và nội dung chữ vẫn có sẵn |
| Lỗi, trạng thái | Nhãn và giải thích bằng chữ; thay đổi trạng thái lái/lỗi giọng được thông báo trong vùng status |

Chưa kiểm thử thiết bị hỗ trợ thật, trình đọc màn hình, sử dụng trên phương tiện hoặc chạy khảo sát mới. Không suy diễn sự phù hợp toàn bộ WCAG từ các phép đo cục bộ. Checklist Phase 05B cần có screen reader, bàn phím, touch thật, browser/device matrix và kiểm thử tác vụ có đồng thuận phù hợp.

[QA và minh chứng](PHASE_05A_QA_REPORT.md) · [WCAG 2.1](https://www.w3.org/TR/WCAG21/)
