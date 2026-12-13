# Kiểm thử Phase 03C

| Phép thử | Trạng thái | Minh chứng |
|---|---|---|
| Regression trước sửa | PASS | 23/23, 10,26 s |
| Suite CPU cuối | PASS | 34/34, 20,96 s |
| Dataset V2 dựng lại, hash và version | PASS | 4/4 Parquet trùng, run/seed/demand tách |
| Tính nhân quả và nhãn | PASS | Perturb future, lag exact, cửa sổ một run, cổng allowlist, 0 và missing, coverage |
| Graph và huấn luyện | PASS | Hướng/row normalization, bước train, masks, CPU, weights-only save/load |
| Engine | PASS | Artifact pin, predict, batch, H5/H15, timestamp/ID/version, fallback và null |
| Repro neural | PASS | LSTM/STGCN same seed max abs diff 0 m/s trên validation; seed khác đo riêng |
| Lint | PASS | Ruff, phạm vi các tệp Python đổi trong phase |
| GPU và VRAM khi chạy model | N/A | Môi trường CPU-only |
| Đối chiếu hiện trường | BLOCKED | Chưa có nguồn quan sát phê duyệt |

Giữ bằng chứng thất bại. Fit lần đầu sai projection của cột nhãn chưa tạo. Đánh giá lần đầu lỗi kiểu cột clock khi xuất subgroup, đã chấm lại cùng registry. Suite đầu sau thay đổi có 33 PASS và 1 FAIL do thư mục Scripts env chưa lên PATH của tiến trình. Chạy lại với PATH cục bộ đã đạt 34/34. Các test và log cũ được giữ để đối chiếu. [Chỉ mục bằng chứng](EVIDENCE_INDEX.md)
