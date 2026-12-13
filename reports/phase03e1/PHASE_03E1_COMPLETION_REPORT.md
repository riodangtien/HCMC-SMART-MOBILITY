# Nghiệm thu kỹ thuật Phase 03E.1

**Đã xây dựng Smart Routing cho SUMO và hoàn thành 40 lượt pilot độc lập.** Graph kiểm lane/connection/vClass và turn guards. Pipeline hỗ trợ bốn policy, lựa chọn tuyến, ETA, mức tham gia/chấp nhận cùng cơ chế áp tuyến qua TraCI. Hai nguồn Word đã đối chiếu checksum. Đề cương, V2, Phase 03E.0 và HistGB pin được bảo toàn.

| Nhóm nghiệm thu | Trạng thái và giới hạn |
|---|---|
| Graph, baseline, traffic-aware, ETA | PASS ở phạm vi mô phỏng. Audit 1.942 road edges V2 và graph fixture riêng. |
| Forecast | Tích hợp H5 tại V2, kiểm fallback. H15 hỗ trợ contract/adapter và unit test, chưa nghiệm thu pilot H15. |
| Phương án | Nhanh nhất AVAILABLE trong tập ứng viên; Ổn định nhất BLOCKED; Xanh nhất dùng proxy quãng đường. |
| SUMO, route acceptance, an toàn cập nhật | PASS ở pilot kỹ thuật; không có teleport/collision trong 40 lượt, test socket fail-stop và freeze cùng đích. |
| Thực nghiệm, ETA và fairness | Báo kết quả ghép, cận dưới, dịch chuyển queue và kết quả bất lợi. Không suy ra tác động bên ngoài SUMO. |
| Test và độ lặp | 67/67 intake, 78/78 cuối; replica so six stream hashes. |
| Replay, Citizen contract, Track A | Catalog v3 và CLI đã thử. Không thu dữ liệu người thật hoặc tích hợp VNeID. |
| RTM | 111 ID giữ nguyên, ledger 14 milestone. ROU-01 và ROU-03 cập nhật trong phạm vi routing pilot. |

Ở fixture, R2 (75%/50%) so R1 giảm trung bình 104,44 giây/chuyến theo thời gian cắt tại cutoff. Ở Văn Thánh V2, R2 không áp thay tuyến adaptive trong cohort chạy và R3 áp 5 lần. R3 cao hơn R2 trung bình 0,13 giây/chuyến. Đọc hai kết quả theo từng mạng; fixture có nhánh thay thế được thiết kế riêng và tải cao gây censoring.

Mở rộng điều phối Văn Thánh vẫn BLOCKED. S2 đầy đủ còn planned vì tối ưu giờ xuất phát ở mốc sau. Tài liệu và gói bằng chứng chờ người dùng nghiệm thu. Phase 03E.2 chưa bắt đầu.
