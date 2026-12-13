# Kế hoạch Phase 03E sau audit

**Chờ người dùng phê duyệt.** Giai đoạn đầu đề xuất 03E.0, với cửa kiểm riêng cho mở rộng điều phối. Track A phối hợp theo lịch ĐC khi GVHD và thủ tục xác nhận.

| Mốc | Công việc và đầu ra | Gate và dừng |
|---|---|---|
| 03E.0-a Sources + network diff | Lập mapping 2146838337 và J1–J7 theo OSM node, SUMO junction, controlled link/lane, layer/bridge, program, foe, storage, detectors. V3 dự thảo riêng, giữ v2. | Có nguồn gốc, validation và diff; không sửa làn/geometry chưa có nguồn. Không có field data thì nêu synthetic. |
| 03E.0-b Thẩm định tín hiệu | Audit chương trình/detector/capacity, fixture từng site actual phase, timeout, stale/missing, yellow/all-red và pedestrian nếu có, fallback. | Nếu dưới 3 site hợp lệ, dừng ở 1 site và đánh dấu cluster BLOCKED. |
| 03E.0-c Hood forecast drift và pilot độc lập | Kiểm obs theo movement và cả pha, đồng nhất closure và support. Paired development seed mới; khóa policy, holdout độc lập; đo effect không chỉ MAE. | Giữ cặp đối chứng và failure; nếu forecast không đổi action, báo cơ chế. Khi gate đủ mới mở 3 site, sau đó 5–7 rồi hành lang với phê duyệt. |
| 03E.1 Routing | Tạo hợp đồng query synthetic, baseline route/ngắn nhất hợp lệ, dynamic cost có version/quality, tách ETA và accept. | Test đường cấm/oneway, time windows, uncertainty, đo thời gian và phân tán queue; không chạy full S2 khi chưa có departure. |
| 03E.2 Giờ khởi hành | Dời giờ trong cửa sổ tự chọn và no-action, giữ planned-demand provenance, ablation route-only/departure-only. | Không làm mất nhóm không linh hoạt, không retune bằng holdout. Đăng ký tỷ lệ khi S2 ổn định. |
| 03E.3 Mobility Clustering | Tập ẩn danh được phép hoặc synthetic có nhãn, ba phân nhóm, clean/scale/time, K-means/Ward, validation. | Chặn cluster V/C 24h nếu chưa capacity. Silhouette, DB, stability và projection có nguồn. Không dùng cho ưu tiên cá nhân. |

Gói 03E.0 dự kiến audit network, mapping bảng, program manifests, signal coverage, regression logs và preregistration. Gói 03E.1/.2 gồm API contract, unit/simulation tests, effect/ETA reports. Gói 03E.3 có hồ sơ feature và method. Thứ tự 03E.0 → .1 → .2, .3 song song khi dữ liệu hợp lệ. Nếu gate thất bại giữ hệ demo replay Phase 03D, không thay file phát hành và không mở quyền ngoài mô phỏng.
