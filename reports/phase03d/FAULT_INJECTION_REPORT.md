# Fault injection và fallback

| Lỗi đưa vào | Quan sát kiểm thử |
|---|---|
| Thiếu detector/reading | Validate trả native fallback có lý do, khôi phục thời lượng pha hiện tại trong giới hạn |
| Stale timestamp | Unit test báo stale, fixture SUMO thực xác nhận hạ về lịch native, không ghi duration trong clearance |
| Graph version sai | Gate báo graph_version_mismatch, model ở ngoài pin có status UNAVAILABLE |
| Model registry sai, artifact vắng | Adapter UNAVAILABLE, S1-C dùng pressure feedback |
| Dự báo ngoài miền hoặc bất thường | Bỏ term forecast; kiểm giá trị >45 m/s và mật độ ngoài envelope bằng fixture mô phỏng đầu vào |
| Controller exception | Latch về program native, log loại lỗi, giữ phase order |
| Action sai min/max, NaN, clearance hoặc downstream | Từ chối có reason; kiểm restore trạng thái native trong scope cho phép |
| Mất TraCI | Unit và fixture SUMO chủ động đóng socket cục bộ; dừng đạt run failed có manifest, không giả lập state mới |
| State actual bất ngờ | Unit test dừng SafetyViolation nếu lamp/program, min duration hoặc native transition sai |

FALLBACK/UNKNOWN/UNAVAILABLE ở forecast có cơ chế degradation về feedback được kiểm. Lỗi state mô phỏng có thể tiếp tục native nếu connection còn, còn mất socket hoặc sai chuỗi actual làm dừng run. Trong 25 run pilot sạch có 0 native fallbacks. Test tiêm lỗi là bằng chứng riêng, không cộng nhầm vào các run can thiệp. [Suite](PHASE_03D_TEST_REPORT.md)
