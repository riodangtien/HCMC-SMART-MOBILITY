# Kiểm thử Phase 03E.3

| Gate | Kết quả | Bằng chứng |
|---|---|---|
| Regression trước thay đổi | 87 passed | `work/preflight-pytest.log` |
| Regression cuối | 101 passed | `work/final-pytest.log` |
| Ruff trên 10 tệp Python Phase 03E.3 | All checks passed | `work/ruff.log` |
| Rebuild độc lập | 9 bảng/panel/registry khớp SHA; 4/4 ID và scientific file checksums khớp | `work/verification/gate.json` |
| Replay và hình học | 4/4 portable models khớp labels; 337/337 full corridor hợp lệ; historical V2 03E.2 v4 16 stream PASS | `work/reproduction.log` |
| Demo | Fit A/Ward mới, replay 720 và compare PASS | `work/demo-*.log` |

14 test bổ sung thực thi schema/hash, timestamp/circle, mapping categorical, train-only và chống leakage, dữ liệu thiếu, outliers/constant, k bất hợp lệ, singleton, seed/Ward, label permutation, profile explanation, aggregation, capacity null, time coverage, privacy/contract và replay JSON. Trong lần chạy tái lập đầu, thứ tự khóa JSON thay đổi thứ tự cột. Đã sửa replay đối chiếu và áp đúng column_order đã lưu, bổ sung regression serialize sort_keys và kiểm mismatch. Historical v4 vẫn đọc được. Không giảm tiêu chí.
