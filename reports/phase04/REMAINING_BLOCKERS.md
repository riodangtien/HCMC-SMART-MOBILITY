# Hạng mục chưa đủ điều kiện

| Phạm vi | Điều kiện mở lại |
|---|---|
| H30/H60, D4, ETA interval 90%, reliable card | Dữ liệu đúng horizon/slot, calibration độc lập, kiểm định coverage và đối chứng đã đăng ký |
| V/C địa phương, multi-junction, DPLA V2 | Đo công suất/lưu lượng, topology, policy/safety và thẩm định chính thức |
| Fairness non-inferiority, CMS | Biên và protocol chốt trước, đủ đồng thuận học thuật, giữ so sánh theo nhóm |
| Dữ liệu người dùng/VNeID thật | Ngoài phạm vi Phase 04. Quy trình pháp lý và đạo đức độc lập |
| Dashboard/Unity/Citizen thật | Phase sản phẩm sau, API projection v1 có giới hạn về queue, multimodal và frame lịch sử thiếu ID |
| Phản ánh hiện trường mock | Route riêng sau khi phê duyệt schema và UX. Thực nghiệm hiện có chỉ synthetic safety events |
| Nhiều subscriber, deployment | Local single-owner đã kiểm. Chưa benchmark nhiều UI đồng thời hoặc production security |

Hệ thống hiện phục vụ nghiên cứu mô phỏng local. Các dependency tùy chọn thiếu trả status riêng. Không dùng thiếu coverage như một giá trị 0.

## Nghiệm thu runtime Phase 04

Đã kiểm lại trên Windows qua launcher, Chrome, HTTP/WebSocket và SUMO. 229 kiểm thử đạt. Đã sửa worker orphan và liên kết PID/cổng launcher. Phase 05A chờ duyệt, các giới hạn nghiên cứu giữ nguyên. [Nghiệm thu](PHASE_04_FINAL_ACCEPTANCE_REPORT.md)
