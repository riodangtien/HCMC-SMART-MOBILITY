# Demo kỹ thuật tại localhost

Một nút V2 dùng viewer Phase 03D cũ. Fixture ba nút dùng `scripts.demo_phase03e0` chọn stage, profile, load, seed, hai policy và giây replay, đọc dấu vết thực của cả ba site, hiển thị KPI và báo xác minh checksum. `scripts.run_phase03e0` in tiến độ mỗi lượt; có stage riêng cho fault. Tùy chọn `--gui` mở SUMO GUI với đúng network fixture và demand của một run fixed đã kiểm tra để quan sát hình học và fixed-time. Trace adaptive đã ghi đọc bằng CLI, GUI này không tái hiện các duration write TraCI của replay adaptive.

```powershell
python -m scripts.demo_phase03e0 <work> --profile morning --load 500 --seed 83211 --policy forecast-on --compare fixed --at 120
python -m scripts.run_phase03e0 replay <work>/independent/morning-500-83211-forecast-on
python -m scripts.demo_phase03e0 <work> --at 120 --gui
```

Đã kiểm tra demo CLI và xác minh chỉ báo legacy cho một run 03D. Nhận diện được binary SUMO GUI. Chưa chạy hiển thị GUI trong phiên audit.
