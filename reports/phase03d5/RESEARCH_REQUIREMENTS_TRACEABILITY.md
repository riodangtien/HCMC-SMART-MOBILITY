# Ma trận truy xuất yêu cầu

111 yêu cầu phân rã theo phạm vi, chức năng, chất lượng và nghiên cứu. Status IMPLEMENTED chỉ áp dụng đúng phần phạm vi có chức năng vận hành và bằng chứng. Mã ưu tiên Cốt lõi kết hợp yêu cầu học thuật bắt buộc và mục tiêu nguyên mẫu của người dùng. Xem Bảng 3 của ĐC và hồ sơ phạm vi để phân biệt hai nguồn cam kết.

CSV giữ đủ 15 cột gồm ID, tên, mô tả, tài liệu, locator, nhóm, ưu tiên, phase, module, trạng thái, bằng chứng, tiêu chí, phụ thuộc, rủi ro và quyết định. [CSV đầy đủ](RESEARCH_REQUIREMENTS_TRACEABILITY.csv) · [Phân tích nguồn](FULL_RESEARCH_DOCUMENT_ANALYSIS.md) · [Sổ quyết định](RESEARCH_CONFLICTS_AND_DECISIONS.md)

| Trạng thái | Số yêu cầu |
|---|---:|
| IMPLEMENTED | 16 |
| PARTIALLY IMPLEMENTED | 22 |
| NOT IMPLEMENTED | 46 |
| BLOCKED | 16 |
| NEEDS VERIFICATION | 2 |
| OUT OF ACADEMIC SCOPE | 3 |
| FUTURE EXTENSION | 6 |

## Phạm vi, quản trị và sản phẩm

| ID và yêu cầu | Nguồn | Trạng thái / Phase | Bằng chứng và cổng |
|---|---|---|---|
| GOV-01 · Mục tiêu liên ngành | ĐC I.3–4; BC `1.8 | PARTIALLY IMPLEMENTED / 03D.5 | Biên bản 03D và hồ sơ audit. GVHD xác nhận dải sản phẩm bắt buộc/hỗ trợ |
| GOV-02 · Khu nghiên cứu | ĐC I.4.2; BC `3.3 | NEEDS VERIFICATION / 03E.0 | Bundle v2 PROVISIONAL. Có nguồn và biên bản GVHD về khu mẫu |
| GOV-03 · Báo cáo tổng kết | ĐC II–III Bảng 3 | NOT IMPLEMENTED / 09 | Có báo cáo phase, chưa tổng kết học thuật. DOCX/PDF có bảng nguồn và kết quả ghi thật |
| GOV-04 · Bộ nguyên tắc thiết kế | ĐC II.3; III Bảng 3 | NOT IMPLEMENTED / 05A | Đặc tả audit. Bộ nguyên tắc có dẫn case và bằng chứng người dùng |
| GOV-05 · Bản thảo bài báo | ĐC III Bảng 3 | NOT IMPLEMENTED / 09 | Chưa có hồ sơ hoàn chỉnh. Bản nộp nội bộ có bảng dữ liệu và provenance |
| GOV-06 · Slide bảo vệ | ĐC III Bảng 3 | NOT IMPLEMENTED / 09 | Chưa có bản nghiệm thu. Slide phân biệt data class, có diễn tập |
| GOV-07 · Triển khai đô thị 2027–2031 | BC `6.3–6.6, Bảng 6.1–6.4 | OUT OF ACADEMIC SCOPE / Ngoài scope | Chỉ tầm nhìn trong BC. Có phê duyệt và nghiên cứu mới nếu xem xét |
| GOV-08 · Smart City Platform | BC `6.6 | FUTURE EXTENSION / Sau 09 | Tầm nhìn BC. Pilot riêng và quyền riêng |

## Hệ sinh thái và dữ liệu

| ID và yêu cầu | Nguồn | Trạng thái / Phase | Bằng chứng và cổng |
|---|---|---|---|
| ECO-01 · Sáu vai trò | BC `3.2, Sơ đồ 3.2; ĐC II | PARTIALLY IMPLEMENTED / 04/07 | Actor simulation và dữ liệu kỹ thuật một phần. Kiểm cả sáu vai trò và giới hạn dữ liệu |
| ECO-02 · Dòng dữ liệu | BC `3.2 | PARTIALLY IMPLEMENTED / 04/07 | Snapshot/run JSONL, chưa có API. ID dữ liệu xuyên lớp, scopes và provenance |
| ECO-03 · Dòng giá trị | BC `3.2 | NOT IMPLEMENTED / 05C/07 | Chỉ đặc tả. Một luồng end-to-end mỗi vai trò cần thiết |
| ECO-04 · Dòng quyết định | BC `3.2, `3.6 | PARTIALLY IMPLEMENTED / 05C/07 | Decision logs tại 03D. Đề xuất, duyệt/từ chối, Safety Gate và audit tách biệt |
| ECO-05 · Dữ liệu tĩnh và động | BC `2.4, Phụ lục A | PARTIALLY IMPLEMENTED / 03E/04 | V2 và manifest, chưa event API. Kiểm version, hash, data_class, quyền và phép đổi VN-2000/WGS84; H3 là đề xuất tổng hợp |
| ECO-06 · Đối chiếu IPF/BPR | BC Phụ lục A.3–A.5 | FUTURE EXTENSION / 08 | 10 dòng ví dụ BC, chưa log 500.000. Có input và log chính thống trước tái tính |
| ECO-07 · Mock identity | ĐC I.5.6; BC `2.3 | NOT IMPLEMENTED / 04 | Placeholder. Mock end-to-end không gửi dữ liệu ra ngoài |
| ECO-08 · Đồng thuận và thu hồi | ĐC I.5.6; BC `3.7 | NOT IMPLEMENTED / 04/05C | Đặc tả UI/API. Test consent off, quyền tối thiểu, xóa bản sao và audit |
| ECO-09 · VNeID, CCCD, OTP và y tế thật | ĐC I.5.6; BC `2.3 | OUT OF ACADEMIC SCOPE / Ngoài scope | Phạm vi đã cấm. Mock-only và test không kết nối |

## GIS, mô phỏng và kiểm nghiệm điều khiển

| ID và yêu cầu | Nguồn | Trạng thái / Phase | Bằng chứng và cổng |
|---|---|---|---|
| SIM-01 · Mạng GIS Văn Thánh v2 | ĐC I.4; BC `2.6 | IMPLEMENTED / 02 | Phase 02 validation, 1.016 nodes. Hash khớp và đọc graph |
| SIM-02 · S0 cố định | BC `3.8.1; ĐC I.5.4 | IMPLEMENTED / 02/03D | 03D đối chứng legacy, KPI và trips cùng hash. Re-run checksum demand, KPI tương đương |
| SIM-03 · Nhu cầu tổng hợp tái lập | BC `3.8.1 | IMPLEMENTED / 02 | Phase 02/03D demand manifests. Hash cùng seed, riêng các nhóm synthetic |
| SIM-04 · S1 Actuated tại pilot | BC `3.8.1; Bảng 4.16 | IMPLEMENTED / 03D | Pilot 25 lượt, fixture thật. Actual signal test, bounded native run |
| SIM-05 · Biến thể Max-pressure | BC `3.5.1; `3.8.1 | IMPLEMENTED / 03D | Pilot cùng seed S0 và trace. Kiểm target, native clearance và fairness proxy |
| SIM-06 · Forecast-assisted và ablation | BC `3.5.1; `3.8.1 | IMPLEMENTED / 03D | 208 batch, so 5 cặp actual và KPI. Ghi cả hiệu ứng bằng 0 với pin khóa |
| SIM-07 · Ý nghĩa forecast cho pha | BC `3.5.1; `3.8.3 | BLOCKED / 03E.0 | Một cạnh ra có số liệu; on/off bằng nhau. Coverage movement phân biệt, holdout mới |
| SIM-08 · Safety Gate và actual trace | BC `3.5.1; `3.8.1 | IMPLEMENTED / 03D | 53 suite, fixture stale/socket, 0 vi phạm pilot. Kiểm actual pha từng giây và không sửa vàng |
| SIM-09 · Khớp J1–J7 | BC `3.2–3.3 | PARTIALLY IMPLEMENTED / 03E.0 | 0/7 khớp trực tiếp; audit tọa độ và TLS gần. Mapping buộc topology, layer, request matrix |
| SIM-10 · Điều phối đa nút | BC `3.3; `3.5 | BLOCKED / 03E.0 | 1/52 đạt gate. Cả site và tương tác fail-safe qua fixture và pilot |
| SIM-11 · KPI kỹ thuật cơ bản | BC Bảng 3.4; ĐC I.5.4 | IMPLEMENTED / 03D | Raw tripinfo, edge logs và pair metrics. Cohort full scheduled và unit khai báo |
| SIM-12 · TTI và V/C có nguồn | BC Bảng 3.4 | BLOCKED / 03E.0/08 | TTI/V/C null. Tỷ số có mẫu số, window và quality flag |
| SIM-13 · Giờ ùn tắc, CO2 và tiếp cận cấp cứu | BC Bảng 3.4 | BLOCKED / 08 | Chưa có các hợp đồng tương ứng. Dữ liệu đủ, ngưỡng đăng ký, không dùng chuyến loại xe như cấp cứu thật |
| SIM-14 · Công bằng nhóm | BC Bảng 3.4/4.18 | PARTIALLY IMPLEMENTED / 03F/08 | Queue/wait theo hướng, không có DPLA. Cổng áp lực, phân nhóm và biên không thua kém công bố |

## Dự báo và năng lực AI

| ID và yêu cầu | Nguồn | Trạng thái / Phase | Bằng chứng và cổng |
|---|---|---|---|
| AIM-01 · ARIMA | BC `2.5, Bảng 2.1, Bảng 4.9 | IMPLEMENTED / 03C | 41/64 cạnh fit đủ. H5/H15 cùng khóa và lưu lỗi fit |
| AIM-02 · Random Forest | BC Bảng 4.9 | IMPLEMENTED / 03AB/03C | Benchmark V2 và metadata. Cùng horizon/mask, report seed |
| AIM-03 · HistGB | BC Bảng 2.1; yêu cầu kiểm current `VI | IMPLEMENTED / 03C | Hai H5/H15 digest khớp, live 03D. Pin hash, validation, fallback |
| AIM-04 · LSTM | BC Bảng 4.9 | IMPLEMENTED / 03C | Replay cùng seed và bảng holdout. Checkpoint, same-key results |
| AIM-05 · STGCN | BC `2.5, `3.3, Bảng 4.9 | IMPLEMENTED / 03C | Ablation và holdout 03C. Ghi variant, cohort, temporal-only đối chứng |
| AIM-06 · Dataset và tách run | BC `3.8.3; A.1 | IMPLEMENTED / 03AB/03C | 888.110 dòng, 18/7/5, 4 checksum dựng lại. Không rò final holdout lịch sử |
| AIM-07 · Các horizon H5/H15 | BC `3.3 | IMPLEMENTED / 03C | Forecast trace/validation metadata. Closed minute, source_age, missing fallback |
| AIM-08 · Khả thi H30 | BC `3.3 | NEEDS VERIFICATION / 03G | 179.056 nhãn train hợp lệ sơ bộ. Coverage từng run/profile, split mới, so baseline |
| AIM-09 · Khả thi H60 | BC `3.3 | BLOCKED / 03G hoặc sau | 2,46% gốc train đủ cặp. Thêm thời lượng và holdout đủ regime |
| AIM-10 · Phân loại giao thông | BC Bảng 4.10 | PARTIALLY IMPLEMENTED / 03G | Chỉ indicator nhị phân. Khóa taxonomy và macro-F1/recall |
| AIM-11 · Ma trận nhầm lẫn | BC Bảng 4.10 | NOT IMPLEMENTED / 03G | Có metric forecast, chưa confusion matrix. Cohort lưu confusion và class support |
| AIM-12 · Cụm hành vi | BC `3.4, Bảng 4.11 | NOT IMPLEMENTED / 03E.3 | Chỉ có đặc tả. K-means/Ward có validation và aggregate |
| AIM-13 · Cụm nút giao | BC `3.4, Bảng 4.12 | BLOCKED / 03E.3 | V/C chưa có mẫu số. Đủ capacity và test cluster stability |
| AIM-14 · Cụm trục đường | BC `3.4, Bảng 4.13 | NOT IMPLEMENTED / 03E.3 | Chỉ edge series theo run. Chuẩn bộ curve cùng thời gian và ổn định |
| AIM-15 · K-means và Ward | BC `3.4/4.5 | NOT IMPLEMENTED / 03E.3 | sklearn có, workflow chưa có. ARI/NMI/label matching và report k |
| AIM-16 · Silhouette và Davies–Bouldin | BC `3.4/4.5 | NOT IMPLEMENTED / 03E.3 | Không có kết quả dự án. Công bố distribution và stability qua seed |
| AIM-17 · UMAP hoặc PCA | BC Hình 3.5 | FUTURE EXTENSION / 03E.3 | Chưa workflow; PCA có trong sklearn. Đánh dấu projection, kiểm không suy hiệu quả |
| AIM-18 · Giải thích AI | BC `2.5, `3.6 | PARTIALLY IMPLEMENTED / 03G | Log rule/forecast status đã có. Tái phát lại lý do đúng trace và nguồn |
| AIM-19 · SHAP hoặc tương đương | BC `2.5 | FUTURE EXTENSION / 03G | SHAP chưa cài; rule reasons hoạt động. Permutation/SHAP kiểm độ ổn định |
| AIM-20 · Reinforcement Learning | BC Bảng 2.1 | FUTURE EXTENSION / 03G hoặc sau | Điều khiển hiện tại theo quy tắc. So baseline và budget, có evaluation độc lập |

## S2, CMS, DPLA và tối ưu người

| ID và yêu cầu | Nguồn | Trạng thái / Phase | Bằng chứng và cổng |
|---|---|---|---|
| ROU-01 · Smart Routing | BC `3.7, `3.8.1; Hình 5.8 | NOT IMPLEMENTED / 03E.1 | Sinh tuyến demand chưa là routing phản hồi. Graph constraints, ETA và so baseline |
| ROU-02 · Departure Time Optimization | BC `3.7, `3.8.1; Hình 5.8 | NOT IMPLEMENTED / 03E.2 | Đặc tả và profile synthetic. Respect time constraints, decline, cùng demand |
| ROU-03 · Tỷ lệ tham gia và chấp nhận | BC `3.8.1, Bảng 4.20 | NOT IMPLEMENTED / 08 | S2/S3 planned. Preregister, ghi N đủ điều kiện/đã nhận/đã theo |
| ROU-04 · Person-delay | BC `3.5.1 công thức (3.1) | PARTIALLY IMPLEMENTED / 03F | Đã có vehicle delay, chưa occupancy. Dữ liệu occupancy synthetic có sensitivity và ngưỡng fairness |
| ROU-05 · CMS năm thành phần | BC `3.5.2, Bảng 3.2 | NOT IMPLEMENTED / 03F | Đặc tả audit. Unit edges, missing, TTL và không hồ sơ dài hạn |
| ROU-06 · Quy tắc ngưỡng và P0–P4 | BC `3.5.2, Bảng 3.3, Sơ đồ 3.5 | BLOCKED / 03F | Hai nguồn đã đối chiếu, chưa chốt precedent. Công bố và test ranh giới/tie/conflict |
| ROU-07 · Giải thích, khiếu nại và xóa CMS | BC `3.5.2; ĐC I.5.6 | NOT IMPLEMENTED / 03F/05C | Đặc tả dòng dữ liệu. Claims giả, xóa score sau chuyến; khách dùng cơ bản |
| ROU-08 · Trigger DPLA | BC `3.5.3, Sơ đồ 3.6 | BLOCKED / 03F | Chưa V/C/occupancy/capacity; test phase không phải lane. Mẫu số người, checks lane và policy được chốt |
| ROU-09 · State machine làn | BC `3.5.3, Sơ đồ 3.6 | NOT IMPLEMENTED / 03F | Đặc tả audit. Synthetic fixture occupancy stale, cancel và safe return |
| ROU-10 · Không gây hại người không ưu tiên | BC Bảng 4.18, H5 | BLOCKED / 03F/08 | Pilot S1 chưa DPLA. Cận trên CI so biên định trước, all scheduled |

## Digital Twin và sản phẩm chạy được

| ID và yêu cầu | Nguồn | Trạng thái / Phase | Bằng chứng và cổng |
|---|---|---|---|
| TWN-01 · Mirror | BC `3.3, Sơ đồ 3.3 | PARTIALLY IMPLEMENTED / 06 | Snapshot/replay CLI; Unity placeholder; BC mục tiêu mức 4 trong thang 5 mức. Renderer khớp frame/timestamp, đánh nhãn replay và phân biệt Twin physical |
| TWN-02 · Forecast layer | BC `3.3, Hình 3.1–3.3 | PARTIALLY IMPLEMENTED / 06 | Model hoạt động; chưa renderer. Legend và elapsed, true/forecast tách |
| TWN-03 · What-if và hai khung | BC `3.3, Hình 5.4 | PARTIALLY IMPLEMENTED / 06/07 | Chọn policy S0/S1 CLI, chưa mưa/split pane. KPI cùng cohort, hai manifest, giải thích khác biệt |
| TWN-04 · 3D mẫu | ĐC III Bảng 3; BC Hình 3.1–3.3 | NOT IMPLEMENTED / 06 | GIS có, thư mục renderer trống. Trình diễn 3D đúng dữ liệu on/offline và attribution |
| TWN-05 · Twin kết nối vật lý | BC `2.7, `3.3 | OUT OF ACADEMIC SCOPE / Ngoài scope | Prototype mô phỏng. Chương trình khác có quyền/hiệu chỉnh |
| TWN-06 · Backend và database local-first | ĐC I.5.4; yêu cầu `XV–XVI | NOT IMPLEMENTED / 04/07 | Tệp giữ chỗ. OpenAPI, test SQLite/locking và schema version |
| TWN-07 · Khởi động một nút offline | BC `6.6; yêu cầu `XV | NOT IMPLEMENTED / 07/09 | Chỉ CLI, chưa launcher. Khởi động localhost và fallback replay khi thấp RAM |
| TWN-08 · Research Defense Mode | BC `3.3, `5.4; yêu cầu `XVI | PARTIALLY IMPLEMENTED / 07 | CLI S0/S1 live/replay đã chạy. Đủ tham số, trạng thái stale/error và xác minh checksum |

## Dashboard, app và tài sản thiết kế

| ID và yêu cầu | Nguồn | Trạng thái / Phase | Bằng chứng và cổng |
|---|---|---|---|
| UX1-01 · Dashboard 01 Trung tâm | ĐC Bảng 3; BC Hình 5.1 | NOT IMPLEMENTED / 05B/05C | Spec audit, app trống. Lọc/zoom theo scope, dữ liệu missing rõ |
| UX1-02 · Dashboard 02 Nút giao | ĐC Bảng 3; BC Hình 5.2 | NOT IMPLEMENTED / 05B/05C | 03D logs, chưa UI. Approve chỉ trong sim, preview và trace |
| UX1-03 · Dashboard 03 Làn | ĐC Bảng 3; BC Hình 5.3 | NOT IMPLEMENTED / 05B/05C | State machine thiết kế. Chuyển trạng thái, timeline và impact theo nhóm |
| UX1-04 · Dashboard 04 Scenario Lab | ĐC Bảng 3; BC Hình 5.4 | NOT IMPLEMENTED / 05B/05C | Replay CLI có, UI trống. Hai run khớp nguồn, replay đúng thời điểm |
| UX1-05 · Dashboard 05 KPI | ĐC Bảng 3; BC Hình 5.5 | NOT IMPLEMENTED / 05B/05C | CSV hoạt động, UI trống. Export kèm manifest, CI khi đủ, kết quả bất lợi |
| UX1-06 · App 01 Đăng nhập/đồng thuận | ĐC Bảng 3; BC Hình 5.6 | NOT IMPLEMENTED / 05B/05C | Chỉ đặc tả. Không thu CCCD/OTP, revoke rõ |
| UX1-07 · App 02 Trang chủ | ĐC Bảng 3; BC Hình 5.7 | NOT IMPLEMENTED / 05B/05C | Chỉ đặc tả. Cache có thời điểm, tải lỗi dễ hiểu |
| UX1-08 · App 03 Gợi ý tuyến/giờ | ĐC Bảng 3; BC Hình 5.8 | NOT IMPLEMENTED / 05B/05C | Chỉ đặc tả. So sánh ETA/uncertainty, từ chối được |
| UX1-09 · App 04 Dẫn đường/làn | ĐC Bảng 3; BC Hình 5.9 | NOT IMPLEMENTED / 05B/05C | Chỉ đặc tả. Không hiện chỉ dẫn authoritative, trạng thái stale |
| UX1-10 · App 05 Đa phương thức | ĐC Bảng 3; BC Hình 5.10 | NOT IMPLEMENTED / 05B/05C | Chỉ đặc tả. Đủ timeline/nguồn demo, không giả giờ thật |
| UX1-11 · App 06 Cảnh báo | ĐC Bảng 3; BC Hình 5.11 | NOT IMPLEMENTED / 05B/05C | Chỉ đặc tả. Không dùng màu duy nhất, expiry, data class |
| UX1-12 · App 07 CMS | ĐC Bảng 3; BC Hình 5.12 | NOT IMPLEMENTED / 05B/05C | Chỉ đặc tả. Hết hạn điểm, lý do truy xuất |
| UX1-13 · App 08 Quyền riêng tư | ĐC Bảng 3; BC Hình 5.13 | NOT IMPLEMENTED / 05B/05C | Chỉ đặc tả. Dễ tìm; xóa/thu hồi client+server đúng scope |
| UX1-14 · App 09 Tiếp cận | ĐC Bảng 3; BC Hình 5.14 | NOT IMPLEMENTED / 05B/05C | Chỉ đặc tả. Keyboard/gesture, read-aloud và không thu bệnh án |
| UX1-15 · App 10 Phản ánh | ĐC Bảng 3; BC Hình 5.15 | NOT IMPLEMENTED / 05B/05C | Chỉ đặc tả. Không upload thật/EXIF, thông báo demo |
| UX1-16 · Design System | ĐC I.3, III Bảng 3; BC Bảng 5.1–5.3 | PARTIALLY IMPLEMENTED / 05A | Đặc tả dựa BC, chưa artifact design. Figma/library + test pairs WCAG |
| UX1-17 · Icon/pictogram | BC `5.3/Hình 5.16; ĐC Bảng 3 | NOT IMPLEMENTED / 05A | Chỉ quy cách. SVG/Figma, names, accessibility và QA |
| UX1-18 · Infographic 10 và storytelling | BC `5.6–5.8, Phụ lục D; ĐC Bảng 3 | NOT IMPLEMENTED / 05A/09 | BC có minh họa đề xuất. SVG/PDF, source và metric đúng |
| UX1-19 · Motion 60 giây | BC Hình 5.18; ĐC Bảng 3 | FUTURE EXTENSION / 09 | Đặc tả tín hiệu đã có. MP4 có storyboard, không fake realtime |
| UX1-20 · Figma tương tác | ĐC Bảng 3; BC `5.4–5.5/D.1 | NOT IMPLEMENTED / 05B | Không có link Figma đã kiểm. Prototypes chạy đầy đủ, handoff cho dev |

## Nghiên cứu người dùng và phương pháp

| ID và yêu cầu | Nguồn | Trạng thái / Phase | Bằng chứng và cổng |
|---|---|---|---|
| USR-01 · Hiện trạng và phân tích thị giác | ĐC I.5.1–5.2 | NOT IMPLEMENTED / Track A | Có GIS tạm, chưa hồ sơ thực địa. Ảnh ẩn danh hoặc notes, codebook và nguồn |
| USR-02 · Khảo sát 100–200 người | ĐC I.3.2, I.5.1, V | BLOCKED / Track A | Chưa mẫu thật. Có consent, n valid, phân bố và quota phê duyệt |
| USR-03 · Phỏng vấn 5–10 người | ĐC I.5.1 | BLOCKED / Track A | Chưa log thật. Thực hiện đủ cohort và phân tích chủ đề |
| USR-04 · Persona, journey và Design Thinking | ĐC Bảng 1; BC Hình 5.24/25 | NOT IMPLEMENTED / 05A/05B | Spec, chưa persona có dữ liệu hợp lệ. Insight/version và iteration logs |
| USR-05 · Vòng 1 10–15 | ĐC I.5.5–5.6; BC `5.9 | BLOCKED / 05B/08 | Chưa người tham gia thật. Nhiệm vụ, severity và iteration report |
| USR-06 · Vòng 2 20–30 đối chứng | ĐC I.5.5, Bảng 2 | BLOCKED / 08 | Chưa người tham gia thật. Lock task/mẫu số, báo order effect |
| USR-07 · Chỉ số SUS | ĐC Bảng 2; BC H6 | BLOCKED / 08 | BC 81,4 mô phỏng. Đủ 10 item, missing rule, ngưỡng xác nhận |
| USR-08 · Hiểu đúng và hoàn thành | ĐC Bảng 2 | BLOCKED / 08 | Chưa đo. Rubric chấm, n và denominator công khai |
| USR-09 · Thời gian, ưa thích và chấp nhận | ĐC Bảng 2; BC H6 | BLOCKED / 08 | Chưa đo. Phân biệt response, intent và action |
| USR-10 · WCAG 2.2 AA | ĐC I.5.5; BC Bảng 5.1 | NOT IMPLEMENTED / 05A/05B/08 | Chỉ tiêu chuẩn dự kiến. Checklist thủ công và vấn đề theo màn |
| USR-11 · Ethics, rút lui và dữ liệu | ĐC I.5.6; BC Phụ lục B | NOT IMPLEMENTED / Track A/04 | Nguyên tắc docs, chưa thực thi nghiên cứu. GVHD duyệt protocol và data sink |
| USR-12 · RQ/H và protocol ghép seed | BC Bảng 1.3, 3.4 và `3.8.3 | PARTIALLY IMPLEMENTED / 08 | Có audit method, pilot chưa xác minh H. Đăng ký trước độc lập và CI/thống kê phù hợp |
| USR-13 · Phân loại dữ liệu và con số nguồn | BC Phụ lục A–D; ĐC II.5.2 | PARTIALLY IMPLEMENTED / 09 | Nhật ký lineage và nhãn partial. Báo cáo tách provenance; không copy số tham chiếu thành kết quả |
| USR-14 · Kiểm định và độ bất định | BC `3.8.3; ĐC I.5.5 | NOT IMPLEMENTED / 08 | Thống kê mô tả 03C/03D. Power test và prespec test trước thu |

## Chất lượng, vận hành và kiểm soát

| ID và yêu cầu | Nguồn | Trạng thái / Phase | Bằng chứng và cổng |
|---|---|---|---|
| NFR-01 · Regression hiện hành | yêu cầu §XIX; BC §3.8.3 | IMPLEMENTED / 03D | 53/53 tại 03D.5. Suite loopback và log không xóa |
| NFR-02 · Hợp đồng dữ liệu và log | yêu cầu §XIX; BC §2.4 | PARTIALLY IMPLEMENTED / 04 | Snapshot v1 và JSONL chưa có API boundary. Schema migration, backward read, bounded gap |
| NFR-03 · Tài nguyên demo | yêu cầu §XV–XIX | PARTIALLY IMPLEMENTED / 07 | Pilot CPU 6,58–16,12 s, chưa full UI. Benchmark launcher+UI+Unity, downgrade có nhãn |
| NFR-04 · An toàn localhost và role | yêu cầu §XV, §XIX; ĐC I.5.6 | NOT IMPLEMENTED / 04 | Chưa backend. Test object access và path checks trong generated code |
| NFR-05 · Export và checksum | yêu cầu §XVI; BC §3.8.1 | PARTIALLY IMPLEMENTED / 07 | Evidence Phase 03D có SHA, chưa workflow UI. Kiểm file cũ/hỏng, run replay nhỏ và schema |
| NFR-06 · Hỗ trợ tiếng Việt và độ tiếp cận | ĐC I.5.5; BC Bảng 5.2–5.3 | NOT IMPLEMENTED / 05A/05C | Specs và handbook, chưa UI. Kiểm 200% zoom, contrast, contrast non-text, đọc số liệu |
| NFR-07 · Phân biệt live và replay | BC §3.3; yêu cầu §XV–XVI | PARTIALLY IMPLEMENTED / 06/07 | CLI đã có LIVE SIMULATION/RECORDED REPLAY. Đồng nhất UI + Unity, không fake real-time |
| NFR-08 · Cấu hình, version và offline | yêu cầu §XV–XIX | PARTIALLY IMPLEMENTED / 04 | Phiên bản CPU và registry đã có; thiếu đặc tả deployment. Khởi động offline từ gói đã chuẩn bị, kiểm tra offline |
