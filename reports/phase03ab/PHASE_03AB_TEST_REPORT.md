# Báo cáo kiểm thử Phase 03A–03B

| Kiểm tra | Bằng chứng |
|---|---|
| Regression trước khi chỉnh source | PASS 14/14 trong 9,80 s; HEAD `96b0d99` sạch |
| Full suite sau thay đổi | PASS **23/23** trong 11,13 s; 14 regression + 9 tests mới, không skip |
| Dữ liệu, feature, alignment | Giữ zero/null/partial khác nhau, kiểm duplicate, horizon chính xác và lag không đi qua sau t |
| Split và graph | Run/seed/demand disjoint, index cạnh sắp thứ tự, adjacency đúng tập key |
| Model/inference | 10 artifact nạp lại và dự báo được, từ chối joblib không tin cậy, metric near zero |
| Randomness / fail policy | Seed fit ổn định, cổng batch giữ status lỗi và các run bị loại |
| Reproducibility | Hình thành 4 Parquet cùng SHA-256. Huấn luyện lặp lại toàn bộ 5 model × 2 horizon. |
| Ruff và skill | Check/format PASS; 13 skill repo được Codex nhận diện, 0 lỗi load |

Đối chiếu 1.305.600 dự báo validation và test, sắp khóa theo model, horizon, split, run, edge và end. Sai khác lớn nhất `5,3291e-15 m/s` dưới tolerance `1e-10 m/s`. CLI độc lập dự báo 628 cạnh ở run `phase03ab-3101`, t=1.800. Cả 480 hàng giao cohort so sánh đều khớp. Các cạnh còn lại đủ feature tại thời điểm dự báo nhưng không có nhãn hợp lệ thuộc cohort đánh giá.

Lệnh: `uv --no-config run --offline --locked --no-sync --group simulation --group plotting python -m pytest -q`. TraCI trong regression cần loopback được phép theo từng lệnh. Bằng chứng: `phase03ab-preflight/pytest.log`, `phase03ab-final-pytest.log`, `phase03ab-repeatability.json` và `phase03ab-skills-check.json`.
