# Sổ rủi ro

| ID | Rủi ro | Mức | Giảm thiểu và chủ thể quyết định |
|---|---|---|---|
| R1 | Đề cương và lộ trình khác sản phẩm/cỡ mẫu/SUS | Cao | Giữ bất đồng trong RD-01–RD-08; nhóm/GVHD xác nhận trước thực nghiệm |
| R2 | Mạng hư cấu bị hiểu là giao thông TP.HCM | Cao | Fixture và manifest gắn nhãn, tách khỏi datasets quan sát; nhóm nghiên cứu giữ truy xuất nguồn |
| R3 | Tải package/loopback bị giới hạn theo phiên | Trung bình | Giữ cache, uv.lock, thực hiện phép thử offline dưới phê duyệt lệnh khi cần. |
| R4 | Bộ phận giao diện hoặc ưu tiên tiết lộ thông tin cá nhân | Cao | Dùng tài khoản và hành trình tổng hợp; phê duyệt riêng cho khảo sát thật |
| R5 | RAM/VRAM hạn chế khi chạy Unity đồng thời huấn luyện | Trung bình | Baseline CPU, replay offline, đo hành lang trước mở rộng |
| R6 | Thay đổi version GIS/SUMO làm lệch kết quả | Trung bình | Khóa phiên bản và checksum, fingerprint cấu hình, smoke cặp seed |
| R7 | UX test thiếu đại diện hoặc có hiệu ứng học | Trung bình | Cân bằng thứ tự, công bố recruitment, mẫu thiếu và giới hạn |

| R8 | Xem 5.000 chuyến đạt cổng như năng lực đường | Cao | Ghi điều kiện profile/seed, 34 teleport và 10.000 FAIL. Không dùng thay hiệu chỉnh. |
| R9 | Giờ áp dụng cấm rẽ và chu kỳ tín hiệu OSM/SUMO thiếu dữ liệu | Cao | Chặn bảo thủ khi sinh tuyến và đánh dấu cần xác minh thực địa. |
| R10 | Horizon AI dài làm lệch chia tập trên một run ngắn | Trung bình | Embargo, giữ trạng thái thiếu và thu đủ dữ liệu trước Phase 03. |

| R11 | Thống kê mô phỏng bị diễn giải là cải thiện giao thông thực | Cao | Chỉ báo mô tả trên 4 test run, đóng mác PROVISIONAL/simulated |
| R12 | MAPE méo vì tốc độ gần 0 và coverage thấp | Cao | MAE/RMSE/WAPE, công bố ngưỡng MAPE và hai mẫu số coverage |
| R13 | Thiếu test tải 5.000, lựa chọn bằng gate có thể gây selection bias | Cao | Lưu run bị loại, không mở rộng tuyên bố test beyond 2.500 |
| R14 | Nạp nhầm model hoặc nhầm thứ tự graph | Trung bình | Dataset/feature/version/checksum và trusted-local, kiểm tra keys |

## Phase 03C · rủi ro còn lại

| Vấn đề | Tác động | Theo dõi |
|---|---|---|
| Cổng chất lượng loại run tải lớn | Thiên lệch về run đủ cổng và thiếu morning/afternoon 5.000 | Giữ ledger, chỉ định tải và profile độc lập cho đợt bổ sung sau |
| Chỉ bốn run có H15 trong cohort tám mô hình | Bootstrap mang tính mô tả | Báo cáo run-level và coverage, tăng replication đã đăng ký |
| J1–J7 provisional, spatial có thể đi ngang cao độ | Liên kết dự báo chưa mô tả đúng đường thực | Chốt khảo sát và vùng với GVHD |
| Snapshot pha và telemetry thiếu | Fallback hoặc UNKNOWN | Đo source availability/latency trước tích hợp |
| Artifact joblib | Có thể chạy code nếu sai nguồn | Chỉ artifact nội bộ, pin registry và SHA-256 trước load |

[Giới hạn Phase 03C](reports/phase03c/REMAINING_BLOCKERS.md)

## Phase 03D

| Rủi ro | Xử lý hiện tại |
|---|---|
| 51 site thiếu program phù hợp hoặc mapping/detector | Giữ native, audit vòng sau, chưa mở cụm |
| Forecast có một cạnh đo và triệt tiêu giữa hai pha | Giữ kết quả null, kiểm observability trước preregistration mới |
| Proxy halting/lane và thời gian đỏ | Báo công bằng theo hướng, chưa khẳng định theo movement/person |
| Tải chiều 2.500 xấu hơn S0 | Giữ cả cặp, đo nhiều seed tại cùng load/profile ở mốc sau |
| Model hoặc kết nối mất | Feedback nếu model mất, native nếu state thiếu, dừng nếu mất TraCI hoặc actual safety mismatch |

[Giới hạn Phase 03D](reports/phase03d/REMAINING_BLOCKERS.md)

## Phase 03D.5

| Vấn đề | Kiểm soát |
|---|---|
| Nhầm nguồn BC với output repo hoặc khảo sát thật | Provenance theo data class, SHA hai nguồn, giữ tham chiếu riêng |
| Pilot không đại diện J1–J7 và mô hình đối xử theo điện thoại/giãn giờ | Audit v3 có link proof, chốt fairness trước 03F và không xếp điểm công dân |
| H60 ít nhãn, drift S0→S1 và penalty triệt tiêu | Feasibility trước cam kết, held-out mới, support từng movement |
| Hai track lệch tiến độ | Chốt token và screens Figma với GVHD, đồng bộ schemas và cổng UX thật |

[Blockers](reports/phase03d5/REMAINING_BLOCKERS.md) · [Nợ kỹ thuật](reports/phase03d5/TECHNICAL_DEBT_REGISTER.md)

## Phase 03E.0

| Vấn đề | Trạng thái và kiểm soát |
|---|---|
| Suy rộng ba nút fixture sang Văn Thánh | BLOCKED, báo cách ly nguồn và danh mục site 1/52. |
| KPI tập hoàn thành thiên lệch ở 2.500 chuyến | Giữ cohort và cutoff, báo person-delay cận dưới, completion và nhóm. |
| Tác động forecast không ổn định | Giữ mọi cặp, báo proposal/approval/actual/KPI và accuracy theo miền hỗ trợ. |
| Occupancy và sức chứa thiếu nguồn thực | Giữ null cho tham số thực địa, giả định fixture đăng ký và có provenance. |
| Bằng chứng cũ và code đổi giữa thử nghiệm | Giữ artifacts, ghi Git và tái lập hai arms theo code bàn giao. |
| Thu thập Track A khi chưa duyệt | Chỉ lưu mẫu trống; chờ ethics và GVHD. |

## Phase 03E.1

| Rủi ro | Kiểm soát |
|---|---|
| Tuyến rẽ hoặc làn không hợp lệ | Kết nối có hướng, vClass, attention current edge/lane, prefix và SUMO acceptance. |
| Chuyển ùn tắc khi nhiều phương tiện cùng chọn | EdgeData, queue từng nhánh, paired-group effect và cohort chưa hoàn thành. |
| HistGB có miền phủ hẹp | Giữ pin V2, H5/H15 tách cổng, log fallback từng cạnh. |
| ETA muộn có MAE nhỏ do chọn mẫu | Báo riêng ETA đầu và ETA update; chưa hiệu chuẩn khoảng tin cậy. |
| Dùng proxy xanh như CO₂ | Nhãn khoảng cách và không đưa số CO₂ chưa kiểm chứng. |
| Dùng baseline tĩnh làm đại diện thực địa | V2 PROVISIONAL, giữ gate 03E.0 BLOCKED, mở thu dữ liệu sau duyệt. |

## Phase 03E.2

| Rủi ro | Kiểm soát |
|---|---|
| Dời chuyến ra khỏi khung đo | Giữ cohort, clearing sau slot cuối và so original/adjusted XML. |
| Đọc tương lai sau query | Bảng reference theo seed khác, khóa input và giữ H5 gate. |
| Đỉnh thứ cấp và ngoại tác lên fixed | Báo lượt vào toàn cửa sổ, queue, P95 và cặp theo ID nhóm cố định. |
| Ngoại suy p/c hoặc phân cụm từ mẫu synthetic | Giữ nhãn demo và tránh coi bằng khảo sát. |
| Trộn S1 đa nút vào pilot | Manifest tách native-fixed, V2 single-site, fixture single-site. |
| Khoảng ETA giả tin cậy | Null khi n validation độc lập không đủ; cần kiểm exchangeability. |

## Phase 03E.3

| Rủi ro | Kiểm soát |
|---|---|
| Gán danh tính hoặc quyền từ nhãn trip | Cấp chuyến tổng hợp và kiểm allowlist Citizen. |
| Hiểu B là V/C 24h | Null capacity, nhãn PROVISIONAL và gate AIM-13. |
| Cluster do scaler/coverage | Giữ metric yếu, dữ liệu thiếu, bootstrap theo run. |
| Nhầm độ lớn với dạng của C | Giữ hai model ID, cùng denominator và báo chênh lệch ARI. |
| Tuyên bố hiệu quả của dự báo hoặc làn ưu tiên | H15 holdout và hiệu chuẩn plan; CMS/DPLA chờ duyệt. |

## Phase 03F.1

| Rủi ro | Kiểm soát |
|---|---|
| Điểm theo người, dùng nghề/nghề nghiệp hoặc thu nhập | Scope chuyến tổng hợp, schema đóng, session no-store và guest planner. |
| Dữ liệu thiếu thành điểm thấp | Null/interval, trạng thái và fallback, không force cấp. |
| Xung đột ngưỡng hoặc coi U=1 là P0 | Raw exact và context tách; duty claim riêng. |
| Gánh nặng cố định và không app | Báo abstention theo nhóm, thử F=0 và giữ tác động bất lợi baseline. |
| Hiểu occupancy giả là quan sát | Ba giả định, rõ người-giây và censored, thiết kế holdout sau khi duyệt. |
| Mở DPLA theo tốc độ hoặc cluster | Điều kiện mô phỏng riêng, chưa đủ V/C/capacity và fairness. |

## Phase 03F.2

| Rủi ro | Kiểm soát |
|---|---|
| Vượt safety khi đổi quyền làn | Empty lane/via, tín hiệu vào đỏ, warning ≥180 s, readback, fail-stop. |
| Nhầm tiên lượng V/C synthetic với quan sát thực | Giữ provenance cùng clock/capacity. |
| Gây hại nhóm không ưu tiên khi tổng người-giây cải thiện | Báo cặp theo nhóm, giữ adverse và không chứng minh non-inferiority. |
| Abort làm mất mẫu khỏi báo cáo | Giữ raw trace, censored, error và mẫu số; không gộp effect. |
| Trộn score nghiên cứu thành quyền con người | CMS theo chuyến tổng hợp, UI chỉ đọc, mạng fixture cô lập. |

## Phase 03G

| Rủi ro | Giảm thiểu và điều kiện |
|---|---|
| ETA cực trị và interval thiếu | Giữ trace, block thẻ ổn định, kiểm tra cost/route và thêm calibration seed |
| Sai mạng hoặc horizon | Trả BLOCKED tại preflight; trace TTL và target |
| Lạm dụng CMS/DPLA/fairness | Giữ fixture and consent scope, chặn V2 và ưu tiên thật |
| Nối dữ liệu qua event sequence | Cursor theo sequence, render theo confirmed simulation timestamp |
| Lấn scope sản phẩm và phần cứng | Bắt đầu một worker loopback sau duyệt, đo tải từng client riêng |

## Phase 04

| Rủi ro | Kiểm soát |
|---|---|
| Worker tiếp tục khi restart | OS lease giữ single ownership, cancel marker, FAILED/INTERRUPTED và giữ raw files |
| WebSocket hoặc HTTP tụt sau | Cursor, bounded page/send, gap, keyframe signal và polling fallback |
| ETA quá lớn | Kiểm cost và halting trên edge, null khi thiếu độ tin cậy |
| Nhầm mode hoặc danh tính | Label scope, mock-only, no raw claims/token trong export |
| Lan phạm vi thiết kế | Phase 05A và Track A cần thẩm định riêng |

## Nghiệm thu runtime Phase 04

Đã kiểm lại trên Windows qua launcher, Chrome, HTTP/WebSocket và SUMO. 229 kiểm thử đạt. Đã sửa worker orphan và liên kết PID/cổng launcher. Phase 05A chờ duyệt, các giới hạn nghiên cứu giữ nguyên. [Nghiệm thu](reports/phase04/PHASE_04_FINAL_ACCEPTANCE_REPORT.md)
