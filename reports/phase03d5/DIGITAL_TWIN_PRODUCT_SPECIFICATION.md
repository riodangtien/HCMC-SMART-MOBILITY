# Đặc tả Digital Twin TP.HCM

| Chế độ | Hiện có | Hợp đồng và nghiệm thu |
|---|---|---|
| Mirror | Loopback SUMO, snapshot v1, CLI và timeline actual | Unity/MapLibre render cùng `run_id, seq, sim_time_s, network_hash`. Nội suy vị trí chỉ cho hiển thị, không tính lại KPI. Stale có age, snapshot replay có dấu RECORDED. Mục tiêu nguồn BC <60 s cần đo từ collector đến render. |
| Forecast | HistGB H5/H15 có pin, coverage và fallback | Overlay nét đứt/lớp tách, chú thích origin/horizon/status/age/coverage, uncertainty khi có cơ sở. H30/H60 disabled/UNKNOWN trước kiểm chứng. |
| What-if | CLI chọn policy, demand, seed và phát lại | Hai run song song theo timeline và synchronized camera hoặc playback; thay kịch bản incidents, mưa/ngập synthetic, đối chứng giữ seed/hash và delta cohort. Không tạo tác động ngoài mô phỏng. |

**Mặt cắt hình ảnh.** Tổng quan khu vực và cận nút có camera chuyển cấp, quy đổi WGS84 → projected/local origin → Unity metres có test, lane/edge/vehicle/tls ID phải ổn định theo graph version. Layer phương tiện, tín hiệu, làn ưu tiên giả lập, heatmap count/queue/speed, future ghosts, sự cố/ngập và cảnh báo. Không suy luận actual lane permission từ đồ họa; thông tin thuộc contract. Bản đồ có nguồn và chế độ bảng cho hỗ trợ tiếp cận.

**Bảo toàn dữ liệu.** Đóng snapshot ở simulator, publish qua API hoặc file replay. Sample/LOD xe chỉ giảm hình vẽ, metric tính từ full cohort. Đồng bộ 2D/3D khi dừng, seek, nhảy frame và reconnect. Tài nguyên ưu tiên pooling, scene nhỏ, giảm particles, 2D replay fallback. Test fixture hai thời điểm và hai kịch bản, xác nhận số đèn/states với source và KPI bằng report. Bản 3D LOD giới hạn theo ĐC, không cam kết city-wide LOD2 của BC. [Batty, Digital twins](https://doi.org/10.1177/2399808318796416)

BC §2.6 dùng VN-2000 cho dữ liệu gốc, WGS84 cho web và H3 tổng hợp theo ô. Giữ đúng CRS theo nguồn, kiểm phép đổi và không dùng H3 như bảo đảm ẩn danh. Với dữ liệu nghiên cứu chưa cấp phép chỉ dùng geography công khai và input synthetic. BC §2.7 phân năm mức từ hình học, dữ liệu tĩnh, đồng bộ, mô phỏng/dự báo đến khuyến nghị có giám sát; thiết kế hướng mức 4 trong scope mô phỏng mẫu. Không gán mức trưởng thành đó cho build hiện tại hoặc gọi là đã đồng bộ hệ vật lý.
