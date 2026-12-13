# Kiểm thử và tái lập

- Trước thay đổi mã, Git intake `6ec8384aef677ba03113fd4989323faec540be29` và 53/53 pass. Sau khi hoàn tất, 67/67 pass, gồm 14 ca thêm. Lint chọn nhóm F/I/UP/B trên các mô-đun thay đổi.
- 5/5 development, 5/5 validation, 60/60 độc lập, 4/4 tiêm lỗi có log stage. Thử ngắt socket thật có manifest failed dự kiến, xác nhận fail-stop. V2 holdout 4/4 runs.
- So sánh tái lập hai policy từ graph build lại. Kiểm tra bằng hash cho graph, demand, timeline, closed minutes, event; so decision sau bỏ latency/runtime và KPI ở các trường chung. Weighted person-delay mới được xuất riêng từ dữ liệu nhóm cũ. Xem `work/repro-r1/reproducibility.json`.
- Lần test đầu sai đầu vào red-service ở đúng ngưỡng thay vì vượt ngưỡng. Lần tái lập đầu làm lộ lỗi tên khóa horizon trong bước chỉnh định dạng. Các log lần đầu được giữ. Sửa khóa, chạy lại predictor và toàn bộ test, so sánh với pilot gốc.
- Legacy v1 đọc được bằng nhánh read-only, v2 xác minh đầy đủ stream checksum. Chưa kiểm thử thao tác GUI tương tác và chưa có chứng nhận tín hiệu thực địa.

| Nhóm | Artefact |
|---|---|
| Python 3.12.15, SUMO 1.29.0, môi trường CPU | manifests, `ENVIRONMENT_LOCK.md` |
| Preflight và final | `work/evidence/phase03e0-preflight-pytest.log`, `work/evidence/phase03e0-final-pytest.log` |
| Phân biệt apply/fallback/actual | `tests/test_phase03e0.py`, trace JSONL, stage logs |
| Failures và độ lặp | V2 lần gọi đầu chưa có run, repro/ và repro-r1/, test attempt logs |
| Integrity | `work/evidence/replay-integrity.json` và ZIP bên ngoài |
