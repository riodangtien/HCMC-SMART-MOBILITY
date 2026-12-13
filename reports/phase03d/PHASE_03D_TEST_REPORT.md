# Kiểm thử Phase 03D

| Lớp | Trạng thái | Bằng chứng |
|---|---|---|
| Regression trước sửa mã | PASS 34/34 | 21,20 s, archive preflight |
| Tổng suite cuối | PASS 53/53 | 25,61 s, gồm 19 bài Phase 03D |
| Unit signal/forecast | PASS | conflict, min/max, clearance, generated sequence, causal time, queue missing, status/runtime fault, forecast range |
| Fixture thật | PASS | fixed/actuated/pressure ghi native all-red, stale fallback, ngắt TraCI lưu manifest |
| Pilot và replay | PASS | 25 lượt + 1 lặp, 0 vi phạm ở site, 8/8 điều kiện lặp |
| GPU, pedestrian clearance hiện trường | N/A | CPU-only, không có controlled crossing trong pilot |
| Nút thứ hai hoặc cụm nhiều nút | BLOCKED tại v2 | Chỉ một site đủ audit |

Lần fixture đầu bị cổng chặn vì chuỗi toàn đỏ có hai ký tự thay vì bốn controlled links. Sửa chiều dài chuỗi trong fixture và dùng log mới. Lần lệnh pilot đầu bị cổng provenance chặn trước khi chạy do chép thiếu ký tự checksum network; đối chiếu lại checksum đầy đủ, giữ log, rồi chạy pilot theo cùng kế hoạch. [Fault injection](FAULT_INJECTION_REPORT.md) · [Chỉ mục](EVIDENCE_INDEX.md)

Codex CLI 0.177.4 `skills/list` từ repo trả 15/15 skill dự án và 0 lỗi, gồm `traffic-signal-optimization`. Giữ output discovery riêng Phase 03D.
