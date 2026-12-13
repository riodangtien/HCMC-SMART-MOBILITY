# Môi trường đã khóa

**Windows 11 Pro x64 · 13/12/2026 (Asia/Bangkok)**

- Workspace `C:/Users/Admin/Documents/Codex/HCMC-SMART-MOBILITY`. Python `3.12.15` x64 do uv `0.13.1` quản lý. Cài dưới `.runtime/python/` và interpreter dự án ở `.venv/Scripts/python.exe`. Codex Primary Runtime chỉ dùng hỗ trợ đọc nguồn và kiểm tra.
- `.python-version` ghim bản patch. `pyproject.toml` giới hạn `>=3.12,<3.13`. `uv.lock` khóa 29 mục tính cả project, 28 gói đã cài trong Windows x64. SHA-256 của lockfile `78bf4268476bbd86a50211b66d0ae0e44efae04f1f688dd1fe5d846c909a135c`.
- Cả `eclipse-sumo`, `traci`, `sumolib` và `sumo-data` dùng `1.29.0`. Cho Git giữ fixture dạng LF để hash byte ổn định giữa các checkout.
- `scripts/setup.ps1` thiết lập `UV_CACHE_DIR` và `UV_PYTHON_INSTALL_DIR` chỉ trong lệnh hiện tại, gọi `uv python install --no-bin --no-registry` rồi `uv sync --locked --group simulation`, không đăng ký Windows/PATH.
- Lần tái kiểm thử dùng `UV_OFFLINE=1` với cache đã có. Cài lần đầu cần HTTPS tới Astral/GitHub và PyPI chính thức. Kiểm thử TraCI chỉ dùng loopback; phiên Codex sandbox có thể cần phê duyệt riêng cho lệnh dùng socket.
- Chỉ thêm gói qua `uv.lock` khi có task, ghi phiên bản trước và sau, rồi chạy nhóm test liên quan. Mốc hiện tại không cần cấu hình toàn cục cho Codex hoặc môi trường hệ thống.

Tái tạo: chạy `./scripts/setup.ps1` từ gốc repo, sau đó `uv --no-config run --offline --locked --no-sync --group simulation python -m pytest -q` khi đã cài và có quyền loopback. [Tài liệu uv](https://docs.astral.sh/uv/concepts/projects/sync/).

## Bổ sung Phase 02

Môi trường Python/SUMO/TraCI/GIS của Phase 01 giữ nguyên. Nhóm plotting mới ghim Matplotlib 3.11.2 và khóa 6 phụ thuộc bổ sung; đối chiếu các version package từ lock trước/sau cho 0 version cũ thay đổi. Khi cần biểu đồ, dùng uv sync --locked --group simulation --group plotting. Pha kiểm thử mô phỏng chạy offline sau khi có raw, bundle và cache.

## Lock Phase 03C · 13/12/2026

Group `deep-learning` khóa `torch==2.9.1+cpu` cho Windows AMD64, index PyTorch CPU chỉ dùng cho torch. Env `.runtime/phase03c-dl` tách `.venv`. Python 3.12.15, SUMO/TraCI 1.29.0, scikit-learn 1.10.0. Lockfile hiện tại SHA-256 `9ac3c2b047a14c0f5a03bf2f10b5503b73678cb956ba3ee43209dcdcf2440536`. Dòng lock ở phần trước ghi mốc Phase 01. [Lệnh tái tạo](reports/phase03c/EVIDENCE_INDEX.md) · [Báo cáo môi trường](reports/phase03c/DEEP_LEARNING_ENVIRONMENT.md)
