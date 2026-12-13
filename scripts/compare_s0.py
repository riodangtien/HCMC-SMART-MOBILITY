"""Verify equality of matched S0 runs, with an explicit floating tolerance."""

import argparse
import json
import math
from pathlib import Path

import pandas as pd

TOLERANCE = 1e-8


def compare(a: Path, b: Path) -> dict:
    left, right = [
        json.loads((run / "manifest.json").read_text(encoding="utf-8")) for run in (a, b)
    ]
    if left["run_id"] == right["run_id"] or {left["status"], right["status"]} != {"completed"}:
        raise ValueError("Comparison requires two distinct successful runs.")
    for key in ("config_sha256", "seed", "network_sha256", "sumo_version", "source_code_sha256"):
        if left[key] != right[key]:
            raise ValueError(f"Runs are unmatched: {key}.")
    for key, value in left["kpi"].items():
        other = right["kpi"][key]
        if isinstance(value, float) and isinstance(other, float):
            if not math.isclose(value, other, rel_tol=0, abs_tol=TOLERANCE):
                raise AssertionError(f"KPI differs: {key}.")
        elif value != other:
            raise AssertionError(f"KPI differs: {key}.")
    tables = (
        "trips",
        "edge-series",
        "queue-series",
        "junction-series",
        "network-series",
        "vehicle-kpi",
    )
    for name in tables:
        pd.testing.assert_frame_equal(
            pd.read_parquet(a / f"{name}.parquet"),
            pd.read_parquet(b / f"{name}.parquet"),
            check_exact=False,
            rtol=0,
            atol=TOLERANCE,
        )
    for filename in ("snapshots.jsonl", "events.jsonl"):
        first, second = [
            [json.loads(line) for line in (directory / filename).read_text().splitlines()]
            for directory in (a, b)
        ]
        for snapshot in [*first, *second]:
            snapshot.pop("run_id", None)
        if first != second:
            raise AssertionError(f"Replay differs: {filename}.")
    return {
        "status": "PASS",
        "run_ids": [left["run_id"], right["run_id"]],
        "seed": left["seed"],
        "config_sha256": left["config_sha256"],
        "numeric_absolute_tolerance": TOLERANCE,
        "tables": list(tables),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.first, args.second), indent=2))


if __name__ == "__main__":
    main()
