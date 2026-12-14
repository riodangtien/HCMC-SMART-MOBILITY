# Tái lập Phase 04

Chạy từ repo ở commit Phase 04 và interpreter 3.12.15. Giữ nguyên layouts của Phase 03C/03E.2/03F.2/03G hoặc cấu hình paths đã kiểm. Dùng lock chứa nhóm backend và simulation. `uv sync --locked --inexact --group backend --group backend-test --group simulation --group plotting --group deep-learning` với UV_PROJECT_ENVIRONMENT trỏ runtime riêng và UV cache ghi trong repo.

1. `CHECK_SYSTEM.bat` và `START_BACKEND.bat -NoBrowser`. Xác nhận localhost.
2. `python -m pytest -q`, kiểm SUMO TraCI loopback khả dụng.
3. `python -m scripts.pilot_phase04 http://127.0.0.1:8000 <new-work> <prior-outputs> <backend-data>` với instance test và database mới. Nếu các ID pilot đã chạy, dùng data directory khác.
4. `python -m scripts.verify_phase04_recovery <new-recovery-work>` tạo server riêng và thử dừng/hồi phục.
5. `python -m scripts.audit_phase04_eta <PHASE_03G> <eta-report.json>`. Dùng `scripts/capture_phase04_console.py` với Chrome sẵn có và user-data-dir thử nghiệm riêng.
6. `STOP_BACKEND.bat` đóng đúng instance local.

Gói Phase 04 có SHA của từng file trong ZIP và checksum ngoài. Dataset/model gốc vẫn giữ nguồn ở các phase trước. Logs từ Windows có timestamp/CPU/RSS dao động. So sánh arm/bật tắt stream bằng checksum khoa học.
