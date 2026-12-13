# Chỉ mục bằng chứng Phase 03C

Hồ sơ nằm cùng các báo cáo trong thư mục bàn giao. Tệp `PHASE_03C_EVIDENCE.zip` có `SHA256SUMS.txt` cho từng entry. Xác minh dung lượng và checksum của ZIP theo file `PHASE_03C_EVIDENCE.sha256` đi kèm. Trong repo, các kết quả lớn được tạo dưới `outputs/` theo quy ước.

| Mục trong ZIP | Nội dung |
|---|---|
| `dataset/` | `dataset.json`, `split.json`, `v2-registration.json`, SHA-256 của Parquet và log dựng lại |
| `runs/` | Ledger AB và 03C, event JSONL, manifest của 26 lượt mới, các manifest và bản tổng hợp quá tải 10.000 từ trước nếu hiện diện |
| `models/` | Registry khóa, model metadata và trọng số local, graph operators, train/validation loss, resource, prediction validation, replay |
| `evaluation/` | Metrics validation/holdout, predicted keys, nhóm run/tải/đường, coverage, J1–J7, paired differences và bootstrap |
| `figures/` | Bốn PNG kết quả, train/validation, tài nguyên và bản đồ |
| `checks/` | Preflight, test cuối, test fail, training/evaluation console, smoke artifact, seed perturbation, skill discovery, thống kê runtime |
| `config/` và `source/` | Lockfile, hai kế hoạch seed, source huấn luyện/chấm/engine/test và bản kê commit |

## Lệnh tái tạo trong repo, PowerShell

```powershell
$env:UV_PROJECT_ENVIRONMENT = Join-Path (Get-Location) '.runtime/phase03c-dl'
$env:UV_CACHE_DIR = Join-Path (Get-Location) '.uv-cache'
$env:UV_PYTHON_INSTALL_DIR = Join-Path (Get-Location) '.runtime/python'
uv sync --locked --managed-python --no-python-downloads --group simulation --group plotting --group deep-learning --default-index https://pypi.org/simple
$env:Path = (Join-Path $env:UV_PROJECT_ENVIRONMENT 'Scripts') + ';' + $env:Path
$env:OMP_NUM_THREADS = '2'
$env:OPENBLAS_NUM_THREADS = '2'
python -B -m pytest -p no:cacheprovider --basetemp outputs/phase03c-recheck
python -B -m services.ai_engine.dataset_v2 --bundle datasets/processed/van-thanh-v2 --graph outputs/phase02-forecast-handoff --target outputs/phase03c-data-recheck
python -B -m services.ai_engine.advanced_train outputs/phase03c-data-recheck outputs/phase03c-train-recheck
$pin = (Get-Content outputs/phase03c-train-recheck/frozen-selection.json -Raw | ConvertFrom-Json).registry_id
python -B -m services.ai_engine.advanced_evaluate outputs/phase03c-data-recheck outputs/phase03c-train-recheck outputs/phase03c-eval-recheck --registry-id $pin
python -B -m scripts.plot_phase03c outputs/phase03c-eval-recheck outputs/phase03c-train-recheck outputs/phase03c-figures-recheck
python -B -m scripts.verify_phase03c_handoff outputs/phase03c-data-recheck outputs/phase03c-train-recheck outputs/phase03c-inference-recheck.json
```

Dataset builder cần graph, raw SUMO edge-series/snapshot và ledger của các run đã được tạo trong repo. Dùng thư mục đích mới, không ghi đè. Replay khác máy có thể có timing, hash artifact và Registry ID khác. Đồ thị dùng OSM © OpenStreetMap contributors, ODbL 1.0. Artifact joblib/pickle chỉ dùng từ nguồn local đáng tin cậy, đối chiếu registry pin và checksum trước khi nạp. [Nghiệm thu kỹ thuật](PHASE_03C_COMPLETION_REPORT.md)
