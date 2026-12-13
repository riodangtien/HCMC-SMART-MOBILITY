# Hạn chế và kế hoạch khắc phục Phase 03D

## Nút pilot và bảy điểm khảo sát

Tọa độ WGS84 từ OSM gốc của `2146838337` là **10,7976516° N, 106,7209612° E**, SUMO XY **(2116,66; 1705,13) m**. Chiếu ngược bundle v2 trùng trong độ chính xác lưu. Node được gắn `highway=traffic_signals`, chiều `forward`. Raw ways nối Nguyễn Hữu Cảnh một chiều và nhánh primary_link Điện Biên Phủ. Đây là mô tả của snapshot OSM, địa bàn vẫn PROVISIONAL.

| Điểm | Node OSM | Khoảng đến pilot (m) | TLS gần nhất theo đường chim bay |
|---|---|---:|---|
| J1 Hàng Xanh | 2030638872 | 1104,7 | `9415490908`, 20,5 m |
| J2 ĐBP–Nguyễn Gia Trí | 729523408 | 739,7 | `13441692404`, 373,1 m |
| J3 ĐBP–hẻm 602 | 2022539300 | 376,7 | `2146838337`, 376,7 m |
| J4 ĐBP–Nguyễn Văn Thương | 7975327079 | 407,8 | `2146838337`, 407,8 m |
| J5 Nhánh ĐBP–Nguyễn Hữu Cảnh | 2028465981 | 104,5 | `2146838337`, 104,5 m |
| J6 ĐBP–Ung Văn Khiêm/Tân Cảng | 728690586 | 332,5 | `14249465714`, 16,4 m |
| J7 Nguyễn Hữu Cảnh–Ngô Tất Tố | 1774287489 | 1096,2 | `14100506944`, 50,1 m |

Cả bảy ID khảo sát tồn tại dưới loại `priority` trong SUMO v2, không phải ID controller. Gần về tọa độ không chứng minh chung nút hay quyền điều khiển movement. Có thể do cách OSM tách node điểm đèn/nút hình học, hướng một chiều, đường nhánh, cầu vượt và phép import/gộp của netconvert. Đo ở 03E.0 theo lane graph, controlled links, requests/conflict, tag layer/bridge, giao cắt ngữ nghĩa và phạm vi phi tuyến. Chốt ID đối chiếu OSM→SUMO→điểm khảo sát với GVHD trước bản v3. Giữ v2 checksum; thay đổi geometry, số làn hoặc pha cần nguồn, diff và review. [Hướng dẫn nhập OSM của SUMO](https://sumo.dlr.de/docs/Networks/Import/OpenStreetMap.html)

## Mức độ bất lợi và chẩn đoán

Cặp chiều 2.500, seed 7104, S0 282,9328 s/chuyến đã lên lịch; actuated +24,2136 s, pressure/forecast-on +21,064 s (+7,44%). Đối chiếu 2.500 ID chuyến với lịch xuất phát giống nhau. Pressure có 1.272 chuyến chậm hơn, 1.032 nhanh hơn, 196 bằng; median delta +1 s, P95 delta +203 s. Actuated có 1.334 chậm hơn, 976 nhanh hơn, 190 bằng; median +1 s, P95 +212,05 s. Đơn vị suy luận vẫn là run, 2.500 chuyến không phải mẫu kết luận độc lập.

Audit lại `edge-series.parquet` cho pressure thấy waiting của làn/hướng gộp theo edge `1508462064` giảm 1.170,22 vehicle-s, `525277407` tăng 606,00 vehicle-s. Edge `1344797775` tăng 17.363 vehicle-s; phía actuated tăng 20.053,77. Đây là chênh lệch đo được, chưa chứng minh cơ chế lan truyền hoặc spillback. Pilot có 0 event theo proxy occupancy ≥70% được ghi, không đủ để loại trừ spillback giữa lần lấy mẫu hoặc ngoài nút. Cycles đổi local, người bị ảnh hưởng, detector chưa bao phủ tải downstream, nhu cầu tổng hợp, turning split bằng nhau và fixed seed là các giả thuyết. Kiểm lại trajectory theo lag, queue crossing/internal links, route class và thời gian, ước lượng turning tỷ lệ có nguồn, và tái lập theo nhiều seed trong từng cặp profile/tải. Giữ outcome bất lợi.

## Forecast, drift và cổng mở rộng

208 batch, 416 predictions, 1.044 quyết định có term H5 khác zero. Chỉ cạnh `1508462063` có phút có speed hợp lệ, trọng số 1/2 ở cả hai pha; subtraction triệt tiêu chênh pressure. 5/5 cặp on/off có 0 khác biệt target/approval, cùng actual timeline và KPI. Cạnh `1416277570` không có speed hợp lệ trong pilot, không suy ra model luôn không có tác dụng. Kiểm join edge feeds với meanData, thời điểm đóng, route thực đi qua edge, khoảng trống detector, turnover và coverage **từng movement/cặp pha** trước thiết kế chính sách xấp xỉ mới.

Đo drift cùng schema, đơn vị và tập edge. Tách missingness/coverage theo movement và t, PSI hoặc Wasserstein theo nhóm đã ghi trước, multivariate MMD nếu mẫu phù hợp; permutation/bootstrap theo run/seed thay vì phút; báo calibration sai lệch MAE, bias và lỗi theo regime, support out-of-domain và tỷ lệ fallback. Dùng tập phát triển controller độc lập, khóa policy/registry trước holdout điều khiển mới với cặp on/off cùng nền và seed; lưu toàn bộ trace, target, approval, actual và KPI. Không dùng pilot đã mở kết quả để xác nhận độc lập. [Dataset shift, Rabanser và cộng sự](https://papers.nips.cc/paper_files/paper/2019/hash/846c260d715e5b854ffad5f70a516c88-Abstract.html)

Cổng theo thứ tự 1 site đã audit → 3 site liên kết → cụm 5–7 → hành lang. Mỗi site cần program/offset, mapping foe matrix, yellow/all-red/pedestrian nếu có, detector, storage, fallback và test đèn actual. Qua cổng sync, tải cơ bản, mất detector, khóa clearance, deadlock/queue starvation, dừng an toàn và giữ S0 v2 làm đối chứng. Hiện mở rộng **BLOCKED** vì 51 site chưa đủ điều kiện.
