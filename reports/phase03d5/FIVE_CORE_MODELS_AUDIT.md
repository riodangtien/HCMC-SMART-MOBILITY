# Rà soát năm mô hình giải pháp

| Mô hình | Hiện trạng có minh chứng | Khoảng trống và cổng tích hợp |
|---|---|---|
| Smart Mobility Ecosystem | S0/S1, jobs local và dữ liệu snapshot/run/decision có trace. Thực thể xe tổng hợp đại diện một số phương tiện. | Sáu vai trò và ba dòng chảy chỉ tích hợp đủ khi Backend/Auth mock, UX, APIs và replay thống nhất run ID và quyền dữ liệu. |
| AI Traffic Priority Engine | ARIMA/RF/HistGB/LSTM/STGCN offline, registry HistGB H5/H15; rule-based signal control một nút, đối chứng on/off, queue và reason logs. | Multiclass, routing, departure, nhu cầu phản ứng, cluster, weighted person-delay và fairness theo cấp chưa có. Toàn mạng báo KPI mô phỏng, chưa có hiệu quả điều phối đã xác minh. |
| Digital Twin TP.HCM | GIS versioned, SUMO, snapshot và replay CLI, closed-loop S0/S1. | Mirror là mô phỏng, chưa có live Unity; forecast chỉ H5/H15 có coverage; What-if cli có phần chọn policy, chưa đủ kịch bản hoặc hai khung đồng bộ. |
| CMS | ĐC I.5.6, BC `3.5.2 có nguyên tắc và công thức, đặc tả được truy xuất ở đây. | Chưa có service, dữ liệu thuộc tính hợp lệ, quy tắc phân giải và test bất lợi nhóm không linh hoạt/điện thoại. |
| DPLA | Báo cáo BC `3.5.3/Sơ đồ 3.6 quy định tham số đề xuất; Safety Gate hiện tại bảo vệ pha đèn. | Chưa có lane state machine, capacity H15, occupancy, tỷ lệ hành khách, công bằng, fallback trạng thái làn. An toàn pha không được đánh dấu thành an toàn làn. |

## Sáu nhóm tác nhân và đường đi dữ liệu

| Nhóm BC `3.2 | Dữ liệu → giá trị → quyết định ở prototype đề xuất |
|---|---|
| Công dân | Điểm đi/đến demo, cửa sổ giờ, lựa chọn opt-in → phương án/ETA và nguồn → chấp nhận hay từ chối; không đăng nhập vẫn xem cơ bản |
| Quản lý mô phỏng | Snapshot/ca trực giả lập → KPI, reason, điều kiện và uncertainty → phê duyệt đề xuất trong simulator sau Safety Gate |
| Vận tải công cộng / nhà vận hành | Tuyến và lịch giả lập, occupancy theo kịch bản → độ đúng giờ và chặng nối → điều chỉnh mẫu kế hoạch |
| Dịch vụ khẩn cấp | Yêu cầu P0 tổng hợp tối thiểu → thời gian tiếp cận theo kịch bản → thực thi nhánh P0 mô phỏng độc lập CMS |
| Nhà cung cấp hạ tầng số | Mock claim, đồng thuận, telemetry nội bộ → kiểm soát truy cập và trace → cấp phạm vi và TTL trong sandbox local |
| Nghiên cứu/doanh nghiệp | Kết quả tổng hợp, manifest và nguồn có phép → tái lập, dữ liệu mẫu/so sánh → chọn run và báo cáo; không xuất lịch cá nhân |

Điều phối toàn mạng đo cả lợi ích và chi phí của nhóm không ưu tiên. `Σ d_k` là vehicle-delay, `Σ n_k d_k` là person-delay, `Σ n_k w_k d_k` là weighted person-delay. BC `3.5.1 nêu `d_k ≥ 0` và ràng buộc mẫu `V_j/C_j ≤ 1,05`. Cần thống nhất free-flow hoặc baseline cho delay, lưu occupancy phân bố có version, không dùng sức chứa danh định như occupancy quan sát, không kích hoạt constraint khi không đo được C. [CMS/DPLA](CMS_DPLA_REQUIREMENTS.md)
