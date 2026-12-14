# Research Defense Mode

Từ repo và môi trường Python đã khóa, dùng `python -m scripts.run_phase03g --help`. Cú pháp tiêu biểu

```powershell
python -m scripts.run_phase03g --root outputs/defense live demo-s0 --network van-thanh-v2 --scenario S0 --seed 95321 --load low
python -m scripts.run_phase03g --root outputs/defense status demo-s0
python -m scripts.run_phase03g --root outputs/defense cancel demo-s0
python -m scripts.run_phase03g --root outputs/defense verify demo-s0
python -m scripts.run_phase03g replay outputs/defense/demo-s0 --kind kpi_summary --limit 5
python -m scripts.run_phase03g --root outputs/defense export demo-s0 demo-s0.zip
```

Chạy status/cancel ở terminal thứ hai khi live đang xử lý. `catalog` liệt kê profile/scenario hợp lệ qua báo cáo catalog. `compare` yêu cầu cùng network/seed/load và run hoàn tất. `replay --kind` lọc forecasts, routing, departure, CMS, DPLA, lỗi hoặc KPI khi record có dữ liệu. Với replay lịch sử, ưu tiên trình chiếu artifact gốc đã xác minh, vì CLI native compatibility chỉ cung cấp projection an toàn. Scope, nhãn LIVE SIMULATION / RECORDED REPLAY, lỗi và BLOCKED hiển thị riêng.
