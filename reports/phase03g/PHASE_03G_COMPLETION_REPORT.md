# Nghiệm thu Phase 03G

**Đã bàn giao lõi nghiên cứu chạy cục bộ** cho HCMC Smart Mobility. Bộ điều phối offline quản lý cấu hình/clock, adapter cho SUMO, model registry, schema v1, trạng thái, hủy, gate an toàn, replay và export. Hợp đồng Backend, Dashboard, Citizen App và Unity sẵn để review trước Phase 04.

- **Kiểm chứng kỹ thuật.** 163 kiểm thử hồi quy lúc tiếp nhận và 192 sau tích hợp. 17 ca tích hợp có đúng trạng thái dự kiến, trong đó 12 hoàn tất, 3 chặn, 1 lỗi được tiêm và 1 lượt hủy đang chạy. Hệ thống đã chạy lại sau hủy. Bốn định dạng replay đọc được và ZIP được kiểm CRC. Kết quả lịch sử, tài liệu nguồn và model pin được xác minh bằng SHA. [Pilot](END_TO_END_PILOT_RESULTS.md)
- **Phân loại.** HistGB t+5 đạt macro F1 0,859 trên năm run holdout với nhãn tốc độ mô phỏng, từ chối khoảng 8,1% số dòng có nhãn. Có 641 trường hợp CONGESTED → CLEAR. Model ở mức candidate nghiên cứu. [Ma trận nhầm lẫn](CONFUSION_MATRIX_REPORT.md)
- **Định tuyến và ETA.** H15 chạy đủ 12 arm-run ghép cặp, không có bằng chứng cải thiện person-delay. Cùng một query cực trị xuất hiện ở H5/H15. H30/H60 không đạt ngưỡng phủ nhãn, ETA interval 90% vẫn BLOCKED. [H15 holdout](H15_ROUTING_HOLDOUT_REPORT.md) · [ETA](ETA_CALIBRATION_REPORT.md)
- **Fairness.** S3 fixture vẫn ghi nhận tăng person-delay cho nhóm không ưu tiên hoặc unresolved ở seed 94202 và 94203. Non-inferiority, chính sách CMS/DPLA và áp dụng ngoài fixture chờ thẩm định. [Fairness guard](FAIRNESS_GUARD_RESEARCH_REPORT.md)
- **Nguồn và chuyển giao.** RTM giữ nguyên 111 ID, 19 milestone liên kết bằng chứng và commit. 29 báo cáo yêu cầu, kèm novelty register và package thật. `scripts/run_phase03g.py` là entry point thống nhất. [Kế hoạch chờ duyệt](PHASE_04_DEVELOPMENT_PLAN.md)

Schema v1 phục vụ tiến độ live và stream miền đã ghi sau khi run kết thúc. Phase 04 sẽ bổ sung endpoint, streaming projection realtime và sản phẩm giao diện khi được duyệt. DPLA Văn Thánh, D4, định danh thật và khảo sát hiện trường vẫn ngoài phạm vi bàn giao hiện tại.
