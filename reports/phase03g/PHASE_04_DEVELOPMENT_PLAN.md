# Kế hoạch Phase 04 chờ phê duyệt

| Thứ tự | Hạng mục | Tiêu chí nghiệm thu |
|---|---|---|
| P0 | FastAPI skeleton, DTO/schema, health, SQLite run metadata, local launcher | 1 worker SUMO; endpoint chỉ loopback; env locked; health, invalid inputs, idempotency, cancellation/recovery và restart diagnostics |
| P1 | Scenario jobs, status polling, audit/replay, artifact/export, WebSocket progress | Kiểm tra reconnect cursor, checksum, slow subscriber, byte/time/rate budgets; phân biệt live và replay |
| P2 | Inference H5/H15, route/departure endpoints | Model/graph/data/time gate, ETA point chỉ cung cấp khi quality hợp lệ, theo dõi lỗi cực trị. Thẻ ổn định và D4 giữ BLOCKED. |
| P3 | Mock Identity, consent, CMS/DPLA research read API | Từ chối thật, opt-in/opt-out, read-only, không lộ claim/token, fixture gating |
| P4 | Dashboard projections, Citizen App projections, Unity stream; thử từng client | Dữ liệu v1 cùng source và null, map CRS vérified, queue và synth lane state; accessibility và flow interactions |
| P5 | Tích hợp giới hạn tài nguyên, demo local và chuẩn bị Track A | SLO thiết lập sau đo; test UI load/error/empty, privacy, no sensitive state, run đơn và bản sạch |

Ngân sách đầu tiên: một job SUMO, forecast CPU, cache nhỏ versioned, WebSocket và frame tốc độ vừa. Đo RAM/CPU thực khi thêm một UI rồi mới thử Unity. H30/H60, field ETA, V/C, nhiều nút hoặc dữ liệu thật đi qua gate riêng. Phase 08 giữ thí nghiệm chính thức và kiểm định power/lặp.

## Track A

1. Đối chiếu đề cương và công cụ đã chuẩn bị. Xin phê duyệt protocol, mẫu đồng thuận, loại dữ liệu được phép, cách lưu và ẩn danh.
2. Tuyển 100–200 người trưởng thành cho khảo sát, 5–10 phỏng vấn có chủ đích. Quan sát hiện trường theo slot và điều kiện, ghi aggregate. Không ghi biển số, vị trí cá nhân hay dữ liệu định danh.
3. Tổng hợp persona và Journey Map sau thu thật. Thiết kế visual identity riêng, design system và Figma bám Hình 5.1–5.15. Phiên bản đầu có ba chế độ live/recorded/unavailable rõ.
4. Hai vòng UX testing về hiểu gợi ý, đọc trạng thái làn, tìm/truy cập consent và nhận biết giới hạn hệ thống. Ghi SUS, task completion, lỗi, thời gian, hướng sửa và phạm vi đại diện. Kiểm tra accessibility bằng keyboard, screen reader, vùng chạm, tương phản, giảm chuyển động và chữ lớn.

Giai đoạn này chỉ chuẩn bị. Thông tin về mẫu, điểm SUS và số liệu trong báo cáo gốc là tài liệu tham chiếu, không phải kết quả Track A của lần triển khai.
