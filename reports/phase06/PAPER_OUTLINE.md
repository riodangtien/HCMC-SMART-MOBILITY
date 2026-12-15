# Dàn ý bài báo (nháp)

Tên làm việc: *Khung Digital Twin tái lập được cho điều khiển tín hiệu, gợi ý hành trình và làn ưu tiên động tại TP.HCM: đánh giá ghép cặp trên SUMO*. Tên và đóng góp chính chốt theo `research_question` trong kế hoạch Phase 06.

1. **Giới thiệu.** Ùn tắc TP.HCM, khu vực ga Văn Thánh. Khoảng trống: thiếu đánh giá tái lập, có kiểm định thống kê và có phân tích công bằng cho hệ tích hợp. Đóng góp: (i) pipeline có thể xác minh (manifest SHA-256, replay, safety gate); (ii) đánh giá ghép cặp 30 seed S0–S3; (iii) phân tích không thua kém cho nhóm không ưu tiên.
2. **Nghiên cứu liên quan.** Theo [sổ đăng ký tính mới 03G](../phase03g/RELATED_WORK_AND_NOVELTY_REGISTER.md): adaptive control, routing/departure, làn ưu tiên động và mobility credits, công bằng giao thông, Digital Twin.
3. **Phương pháp.** Mạng V2 từ OSM (ODbL), nhu cầu tổng hợp, kịch bản S0–S3 ([catalog](../../services/unified/catalog.py)), model HistGB H5/H15, CMS và DPLA, định nghĩa KPI ([KPI](../../docs/KPI_DEFINITIONS.md)).
4. **Thiết lập thí nghiệm.** Theo [kế hoạch đăng ký trước](PHASE_06_PREREGISTRATION.md): seed, tải, thứ tự, phép kiểm, Holm, biên không thua kém, quy tắc dừng.
5. **Kết quả.** Bảng từ `analyze_phase06_batch` (REPORT.md, analysis.json): H1, H5 xác nhận; H2, ablation DPLA, thành phần là khám phá. Hình phân bố hiệu ghép cặp và CI.
6. **Thảo luận.** Kết quả bất lợi, độ nhạy, vì sao S3 chỉ có trên fixture.
7. **Hạn chế.** Dữ liệu tổng hợp, chưa hiệu chỉnh GEH/RMSE với số đếm thật, một nút trên 52 ở V2, định danh mock, chưa có người dùng thật.
8. **Tái lập.** Mã, cấu hình, hash mạng và model, ledger và artifact, DOI (Zenodo) khi công bố.
9. **Kết luận và hướng tiếp.** Hiệu chỉnh bằng dữ liệu quan sát, thí điểm shadow mode, Track A.
