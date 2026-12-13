# Đối chiếu khả năng tái lập

- Hai lần dựng mạng từ raw OSM cùng SHA-256 cho network bytes giống hệt `76ec65afc81fc219875c07853e5c5fbd0e2a330b76f24088c1f25fb2f5392dd5`.
- `phase02-s0-100` và `phase02-s0-repeat42` dùng seed 42, cùng config hash `fac314a5cbe66f7091ae34cb1a9f4238bce6fe76789bcdd26c02305316693492`, cùng code commit `3234095`. Tolerance tuyệt đối `1e-8` cho số thực. Cả hai hoàn thành 100/100, 3.693 bước, P95 283,25 s.
- So KPI, bảng trip, edge, queue, junction, network và vehicle. Log sự kiện và snapshot bằng nhau sau khi bỏ riêng run ID. Không yêu cầu thời gian wall hoặc RSS giống nhau.
- `phase02-s0-seed73` có demand hash khác, cùng mạng, hoàn thành 100/100 sau 3.745 bước, mean 182,51 s, P95 299,50 s. Seed 42 mean 151,48 s. Hai seed chỉ xác minh cơ chế sinh nhu cầu và độ nhạy, không đủ suy luận thống kê.

Tái chạy từ bản mạng cung cấp hoặc dựng lại bằng raw OSM đã khóa. Dùng ID mới để kết quả cũ không bị ghi đè.

```powershell
$bundle = 'datasets/processed/van-thanh-v2'
./.venv/Scripts/python.exe -m services.simulation.engine --bundle $bundle --run-id demo-a --profile morning --trips 100 --seed 42
./.venv/Scripts/python.exe -m services.simulation.engine --bundle $bundle --run-id demo-b --profile morning --trips 100 --seed 42
./.venv/Scripts/python.exe -m scripts.compare_s0 outputs/demo-a outputs/demo-b
```
