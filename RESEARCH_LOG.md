# Nhật ký nghiên cứu

**13/12/2026 · Phase 01.** Đọc lại ba DOCX và các báo cáo Phase 00. Ghi nguồn và chênh lệch phạm vi trong `docs/REFERENCES.md` và `docs/RESEARCH_SCOPE_DECISIONS.md`. Chưa thu dữ liệu quan sát hoặc khảo sát. Chưa sử dụng số tham chiếu của S1 như kết quả mới.

Tạo một giao lộ hư cấu nhằm kiểm tra đèn, tuyến và tám phương tiện, cùng một GeoJSON độc lập cho CRS. Đầu ra kỹ thuật thuộc lớp `simulated`, đầu vào fixture thuộc lớp `synthetic`. Log, checksum, thiết lập và kết quả đo nằm trong `outputs/` và báo cáo smoke. Các lượt kiểm tra không tính vào 120 lượt nghiên cứu của lộ trình.

## 13/12/2026 · Phase 02

Nhận nghiệm thu Phase 01. Chạy lại 5 test. Thu snapshot đường OSM công khai, lưu giấy phép, thời điểm và checksum. Xây mạng, phân biệt tag thực tế với giả định. Đo S0 tổng hợp theo tải và giữ cả lần thất bại. Nấc 10.000 chưa hoàn tất 3.955 chuyến tại giờ cắt; giữ chúng trong cohort. Hai seed 42 tái lập và seed 73 thay đổi lịch. Chưa thu khảo sát hoặc số đếm thực địa. Xem [báo cáo](reports/phase02/PHASE_02_COMPLETION_REPORT.md).

## Phase 03A–03B

Người dùng nghiệm thu kỹ thuật Phase 02. Audit bản forecast gốc, nonzero/zero/null và khoảng cuối. Chẩn đoán thêm với cutoff 6.300 s, không can thiệp cấu hình demand hay xóa lượt trước. Phê duyệt kỹ thuật pilot và ghi 19 lượt sinh, gồm 16 được nhận. Thiết kế đánh giá toàn run độc lập, đào tạo CPU. Phân tích bootstrap theo run mô tả; chưa có ý nghĩa thống kê hay kết luận thực địa. [Bàn giao](reports/phase03ab/PHASE_03AB_COMPLETION_REPORT.md).

## 13/12/2026 · Phase 03C

Dataset mô phỏng V2 tăng từ 16 run của V1 lên 30 run với holdout mới năm run. Tập tám mô hình có 4.555/3.074 khóa. LSTM H5 và STGCN H15 có MAE thấp nhất trên khóa chung; ablation chưa củng cố lợi ích graph. Lưu phân tích cluster run và coverage riêng trước khi suy luận. ARIMA, LSTM và STGCN có implementation nội bộ hoặc API chính thức, GRU và DCRNN để đọc mở rộng. [Báo cáo phương pháp](reports/phase03c/STGCN_ARCHITECTURE.md) · [Phân tích](reports/phase03c/AI_STATISTICAL_ANALYSIS.md)

## Phase 03D · 13/12/2026

Trong phạm vi một site, 25 lượt ghép seed, cùng nhu cầu. Hai teleport ở S0 dense; 25/25 run hoàn tất, 0 vi phạm tín hiệu quan sát. Chiều 2.500 trips pressure/forecast-on tăng cận dưới thời gian toàn cohort 21,064 s. Forecast-on/off không đổi actual lights hoặc KPI trong 5 cặp. Kết quả phản ánh cấu hình mô phỏng và cho thấy cần kiểm độ phủ phân biệt pha trước khi thêm H5 vào thiết kế thử độc lập.

[So sánh](reports/phase03d/S0_S1_COMPARISON.md) · [Ablation](reports/phase03d/FORECAST_ABLATION_REPORT.md)

## Phase 03D.5 · 13/12/2026

Đọc nguồn gốc 104 trang và đề cương 12 trang theo metadata Word. RTM 111 dòng. Regression đọc-only về code đạt 53/53. So lại 2.500 chuyến chiều theo ID cùng lịch, pressure delta +21,064 s toàn cohort, median +1 s và P95 +203 s; mô tả ở một seed. GIS xác minh pilot cách J5 104,5 m theo geodesic, không khớp controller trực tiếp với J1–J7. Kiểm feasibility H30/H60 bằng nhãn t+h exact, không train. Các giá trị BC là tham chiếu, không thay cho khảo sát hoặc pilot hiện tại.

[Phân tích Phase 03D](reports/phase03d5/PHASE_03D_LIMITATIONS_AND_REMEDIATION.md) · [Kế hoạch kiểm chứng](reports/phase03d5/SCIENTIFIC_VALIDATION_PLAN.md)

## Phase 03E.0 · 13/12/2026

OSM/SUMO audit ánh xạ 7 điểm, 52 TLS và một site đủ điều kiện. 53/53 preflight, 67/67 sau code. 60 runs độc lập fixture, 4 runs bổ sung HistGB tại một nút V2. Forecast-on có 36 approval khác tại feedback giống nhau nhưng thời gian trung bình chuyến hoàn thành tăng 3,746 s so với forecast-off. Phase 03D seed 7104 duy trì kết quả bất lợi và không quy nguyên nhân khi thiếu trajectory hoàn chỉnh. Người tham gia Track A chưa được tuyển.

## Phase 03E.1 · 14/12/2026

40 lượt pilot độc lập ghép theo seed và lịch, cả hai mạng giữ đèn cố định. R2 cải thiện cohort trên fixture, nhưng trên V2 R2 không áp reroute; R3 áp năm lần và mean cặp +0,127 s so R2. Các kết quả đều thuộc mô phỏng, giữ 03E.0 và hai nguồn Word nguyên trạng.

## Phase 03E.2 · 14/12/2026

Hai seed ghép mỗi mạng, 16 lượt native-fixed cùng 4 lượt tích hợp S1 riêng. Fixture D3 − D0 giảm 344,83 s chi phí tương đương mỗi chuyến; V2 tăng 0,26 s và không đổi giờ. Trong độ nhạy fixture 100%/100%, đỉnh thứ cấp tăng 12 lên 17 chuyến/5 phút. 12 chuyến fixed trên fixture xấu hơn trong cặp D3–D0 dù giữ giờ. Không dùng dữ liệu người thật hoặc giữ kết quả mô phỏng như bằng chứng thực địa.

## Phase 03E.3 · 14/12/2026

Ba bài toán có đơn vị độc lập. A k=8 trên 720 chuyến tổng hợp có silhouette 0,595; bỏ route distance giảm ARI xuống 0,537. B k=3 trên 28 nút proxy có silhouette 0,226; đổi robust scaler ARI 0,084. C Ward k=2 trên 100 đoạn mỗi biểu diễn có ARI shape–magnitude −0,035. Chưa có 24h V/C hoặc dữ liệu dân cư. Nhãn và catalog chỉ phục vụ nghiên cứu mô phỏng.

## Phase 03F.1 · 14/12/2026

480 chuyến tổng hợp, reference 82 score đủ và 26/38 ca so ngưỡng/ma trận khác cấp. Bỏ F với trọng số phân bổ lại cho 198 score đủ, 47/118 chuyến lịch fixed. Sáu lượt lịch sử seed 86121, không can thiệp CMS. Văn Thánh V2 S2–S1 +0,33 s mean và +62 s worst case. Không có bằng chứng non-inferiority hay chính sách chính thức.

## Phase 03F.2 · 14/12/2026

Ba seed độc lập, mỗi seed năm arm, 558 chuyến/arm và 15/15 run hoàn tất. Hai S3 kích hoạt và trả thực tế, một seed hủy. Chênh person-delay S3–S2 là 0, +4.036 và −1.910 người-giây. Nhóm không ưu tiên/chưa phân cấp tăng +1.678 và +1.121 người-giây trong hai ca kích hoạt. ROU-10/H5 còn BLOCKED.

## Phase 03G

Ngày địa phương 14/12/2026. Preflight 163 PASS. Pinned H15 tham gia 627 lượt query có forecast, không cải thiện delay trên ba seed. Candidate macro F1 0,859, 641 lỗi CONGESTED sang CLEAR. Wide ETA tail 76.624 s giữ trong số liệu. Cả nominal, adverse, blocked và lỗi đều nằm trong package; chưa có mẫu field/UX. [Kết quả](reports/phase03g/PHASE_03G_COMPLETION_REPORT.md)

## Phase 04

Ngày 14/12/2026. Tái lập edge cost 76.682,213 s từ 31,11 m chia 0,0004057003 m/s ở seed 95312, t=2.940 s. Dùng product guard để trả ETA_UNAVAILABLE, giữ lịch sử. Kiểm checksum parity S3 stream on/off và confirmation clock từ worker. [ETA](reports/phase04/ETA_QUALITY_GUARD_REPORT.md) · [Kiểm thử](reports/phase04/PHASE_04_TEST_REPORT.md)

## Nghiệm thu runtime Phase 04

Đã kiểm lại trên Windows qua launcher, Chrome, HTTP/WebSocket và SUMO. 229 kiểm thử đạt. Đã sửa worker orphan và liên kết PID/cổng launcher. Phase 05A chờ duyệt, các giới hạn nghiên cứu giữ nguyên. [Nghiệm thu](reports/phase04/PHASE_04_FINAL_ACCEPTANCE_REPORT.md)
