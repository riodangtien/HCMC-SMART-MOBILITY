# Báo cáo kiểm thử Phase 02

| Lớp | Kết quả | Điều kiện và bằng chứng |
|---|---|---|
| Phase 01 chạy lại trước lập trình | PASS, 5/5 | Git HEAD `fbc34b1`, working tree sạch, Python 3.12.15, SUMO/TraCI 1.29.0, GeoPandas 1.2.1 |
| Tổng bộ cuối | PASS, 14/14 trong 10,05 s | Gồm 5 regression Phase 01 và 9 test Phase 02, không skip. `phase02-tau-pytest.log`. |
| GIS và mạng | PASS | Hai lần dựng cùng network hash. 526 hướng, 52 signal controller, route hợp lệ theo class và kiểm tra hướng, topology, pha. |
| KPI unit | PASS | 5 test tổng hợp các trường KPI, chia thời gian, dtype/format và mô hình xe. |
| Integration | PASS | Route và cấu hình lỗi, bundle thiếu, run ID trùng, socket mất, wall quá hạn, horizon còn xe và log lỗi. |
| Đầu ra dữ liệu | PASS | 7/7 bảng đồng nhất CSV, JSON, Parquet trên mỗi run 100 và 5.000. Snapshot v1 và nhật ký sự kiện. |
| Reproducibility và seed | PASS | Hai seed 42 khớp; seed 73 đổi hash demand và vẫn hoàn thành. |
| Benchmark | PASS về thu và báo số đo; **FAIL** ở nấc 10.000 | Nấc cuối trượt cổng tỷ lệ hoàn thành và teleport. Log, manifest và bảng cohort được giữ. |
| GUI tương tác | N/A | Không mở GUI; đường nghiệm thu dùng headless. |
| QA | PASS | Ruff check/format; lock không đổi phiên bản bất kỳ gói Phase 01 nào. Thêm matplotlib 3.11.2 và 6 phụ thuộc vào group plotting. |

Lệnh chính `uv --no-config run --offline --locked --no-sync --group simulation --group plotting python -m pytest -q`. Trong sandbox cần phê duyệt loopback theo lệnh. Các phép thử dữ liệu và chạy đã thực hiện trong repo riêng. Không tác động hạ tầng giao thông, không chạy bộ 120 lượt chính.
