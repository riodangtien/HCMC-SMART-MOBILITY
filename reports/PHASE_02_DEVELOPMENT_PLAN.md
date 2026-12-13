# Kế hoạch đề xuất Phase 02

Phase 02 chờ nghiệm thu Phase 01 và phê duyệt riêng. Trọng tâm là S0 trên hành lang đã xác nhận, làm nền cho hướng C.

| Thứ tự | Công việc | Tiêu chí chuyển bước |
|---|---|---|
| 1 | Xác nhận với GVHD địa bàn, sản phẩm học thuật, cỡ mẫu, ngưỡng SUS và nguồn được phép | Ghi lại quyết định RD-01 đến RD-06 và các mốc cần sửa |
| 2 | Chuẩn hóa bản đồ và nhu cầu cho một khu vực nhỏ | Có CRS, nguồn, giấy phép, network version, kiểm topology và snapshot metadata |
| 3 | Hiệu chỉnh S0, đo ca nhỏ trước | Run manifest ghi seed và input, có throughput, completion, delay, fallback và KPI tái lập |
| 4 | Chốt phương pháp baseline AI và điều khiển mô phỏng | Tập dữ liệu theo thời gian, baseline CPU, tiêu chí so sánh và ràng buộc đã xác nhận |
| 5 | Hoạch định P2 stack và API | Chỉ khóa FastAPI/Uvicorn/Pydantic, React/TS/Vite/MapLibre, WebSocket và browser test khi có contract và yêu cầu cụ thể |
| 6 | Quyết định lưu trữ và mốc 3D | Tiếp tục file nếu đủ; nếu chọn DB/Unity, có kế hoạch và quyền riêng trước setup |

120 lượt chính, thu người thật và mô hình toàn thành phố nằm ngoài gói Phase 02 đề xuất ban đầu. Xem `docs/MASTER_ROADMAP.md` và `docs/RESEARCH_SCOPE_DECISIONS.md` trong repo.
