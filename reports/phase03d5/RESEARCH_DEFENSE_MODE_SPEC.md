# Research Defense Mode

Defense Mode tích hợp với D01/D02 (quan sát), D04 (chạy/so sánh) và D05 (KPI/export). Giám khảo chọn S0–S3, số chuyến, profile, seed, tỷ lệ tham gia. Lựa chọn AI dự báo, định tuyến và làn chỉ xuất hiện hoặc được bật nếu scenario hỗ trợ. S0/S1 đã có CLI chọn policy, demand và seed. S2/S3 ở trạng thái chưa thể chạy. Đối chiếu báo cáo demo trong bộ Phase 03D đã phát hành.

| Bước | Hành vi |
|---|---|
| Khởi động | Một nút launcher cục bộ kiểm binary/network/model và tài nguyên, chọn demo nhẹ hoặc replay checksum đúng. |
| Cấu hình | Preview ghi input hashes, run plan, quyền, điều kiện safety, expected duration. Preset nhẹ đề xuất 100 hoặc 500 chuyến, seed do giám khảo nhập, 1 job SUMO. |
| Live | Hiện LIVE SIMULATION, progress, can stop, lane/tls/vehicle và decision, support/fallback. Data age tách thời gian wall và sim. |
| Replay | Hiện RECORDED REPLAY với run ID, checksum và ngày ghi, hỗ trợ pause/seek, view 2D/Unity và bảng dữ liệu. Nếu dữ liệu hỏng thì báo lý do. |
| So sánh | Ghép theo input nền và KPI denominator, không ẩn lỗi hoặc kết quả bất lợi. So sánh 2D/3D và timeline đồng bộ nếu cùng đơn vị/cửa sổ. |
| Xuất và tái chạy | Xuất CSV/JSON, cấu hình, run manifest, snapshots/decisions, raw artifacts được phép, hashes và hướng dẫn replay. Copy config tạo run ID mới. |

Máy tham chiếu i5-12400F, RAM 16 GB, RTX 3050 6 GB. Thử 2D+Unity trong cấu hình 1 job CPU; preset giảm xe hiển thị/LOD, map cache và replay 2D, đo RAM/VRAM trước chốt. Ưu tiên có kịch bản quay lại replay khi thiếu tài nguyên, mất TraCI, job timeout hoặc thiết bị hiển thị yếu; người dùng phải thấy mode đã thay đổi. Gói hoạt động không Internet với dữ liệu đã chuẩn bị. Phase 07 cần diễn tập full hoặc có nhánh disabled theo điều kiện, không lập trình sẵn kết quả “AI thắng”. [Yêu cầu phi chức năng](SYSTEM_NON_FUNCTIONAL_REQUIREMENTS.md)
