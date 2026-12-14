"""Shared paths and strict JSON serialization for the offline research engine."""

import json
import re
from pathlib import Path

from scripts.prepare_network import sha256
from scripts.run_smoke import ROOT

PLAN = ROOT / "simulation/configs/phase03g-preregister.json"
FORECAST_DATA = ROOT / "outputs/phase03c-dataset-v2"
FORECAST_MODELS = ROOT / "outputs/phase03c-models-v2-ready"
REPORT_METRICS = ROOT / "outputs/phase03c-evaluation-ready"
V2_NETWORK = ROOT / "datasets/processed/van-thanh-v2"


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path: Path, value):
    path.write_text(
        json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def lines(path: Path):
    with path.open(encoding="utf-8") as f:
        yield from (json.loads(line) for line in f if line.strip())


def safe_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,63}", value):
        raise ValueError("INVALID_RUN_ID")
    return value


def verify_files(root: Path, index):
    for name, digest in index.items():
        path = (root / name).resolve()
        if not path.is_relative_to(root.resolve()) or not path.is_file() or sha256(path) != digest:
            raise ValueError(f"ARTIFACT_CHECKSUM_MISMATCH:{name}")
