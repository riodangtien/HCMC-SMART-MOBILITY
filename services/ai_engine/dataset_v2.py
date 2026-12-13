"""Seal the expanded cohort before fitting. The published Phase 03AB test is excluded."""

import argparse
import json
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from scripts.prepare_network import sha256
from scripts.run_smoke import ROOT, fingerprint, write_json
from services.ai_engine.dataset import build_dataset, disjoint_runs

AB_FILES = ("phase03ab-pilot.json", "phase03ab-extension.json", "phase03ab-supplement.json")
NEW_PLAN = ROOT / "simulation/configs/phase03c-v2-plan.json"
COVERAGE_PLAN = ROOT / "simulation/configs/phase03c-v2-coverage-plan.json"
C_FILES = {
    "phase03c-pilot.json": NEW_PLAN,
    "phase03c-extension.json": NEW_PLAN,
    "phase03c-coverage-pilot.json": COVERAGE_PLAN,
    "phase03c-coverage-extension.json": COVERAGE_PLAN,
}
SAFE_FEATURES = [
    "speed_mps",
    "density_veh_km",
    "entered_veh",
    "left_veh",
    "waiting_vehicle_s",
    "vehicle_count_mean",
    "speed_lag_1",
    "speed_lag_2",
    "speed_lag_3",
    "speed_roll_mean",
    "speed_roll_std",
    "speed_roll_count",
    "incoming_speed",
    "outgoing_speed",
    "spatial_speed",
    "incoming_sample_count",
    "outgoing_sample_count",
    "spatial_sample_count",
    "green_fraction",
    "congestion_indicator",
    "length_m",
    "speed_limit_mps",
    "lane_count",
    "in_degree",
    "out_degree",
    "direction_sin",
    "direction_cos",
]
DYNAMIC_FEATURES = ("speed_mps", "density_veh_km", "left_veh")


def assemble(run_root: Path, bundle: Path, graph: Path, target: Path) -> dict:
    if target.exists():
        raise FileExistsError(target)
    lineage = {}
    previous_seeds = set()
    selected, rejected = [], []
    legacy_test = []
    net_hash = sha256(bundle / "network.net.xml")
    declarations = {}
    for source in set(C_FILES.values()):
        plan = json.loads(source.read_text(encoding="utf-8-sig"))
        declarations[source] = {
            seed: row for row in plan["cases"] for seed in (row["seed"], row["fallback_seed"])
        }
    for name in (*AB_FILES, *C_FILES):
        path = run_root / name
        ledger = json.loads(path.read_text(encoding="utf-8-sig"))
        lineage[name] = sha256(path)
        if ledger["network_sha256"] != net_hash:
            raise ValueError("Run ledger graph hash mismatch.")
        if name in C_FILES and ledger["plan_sha256"] != sha256(C_FILES[name]):
            raise ValueError("Phase 03C ledger plan checksum mismatch.")
        for row in ledger["attempts"]:
            seed = row["actual_seed"]
            if name in AB_FILES:
                previous_seeds.add(seed)
                if row["split"] == "test":
                    if row["accepted"]:
                        legacy_test.append(row["run_id"])
                    continue
            else:
                wanted = declarations[C_FILES[name]].get(seed)
                if (
                    seed in previous_seeds
                    or not wanted
                    or wanted["stage"] != ledger["stage"]
                    or any(row[k] != wanted[k] for k in ("split", "profile", "trips"))
                ):
                    raise ValueError("New run is not an independent, registered case.")
                previous_seeds.add(seed)
            if row["accepted"]:
                selected.append(row)
            else:
                rejected.append({"ledger": name, **row})
    stages = {
        split: [r["run_id"] for r in selected if r["split"] == split]
        for split in ("train", "validation", "test")
    }
    if set(stages["test"]) & set(legacy_test):
        raise ValueError("Published test IDs leaked into dataset V2.")
    staged = run_root / (target.name + "-lineage-input.json")
    if staged.exists():
        raise FileExistsError(staged)
    write_json(
        staged,
        {
            "plan_sha256": fingerprint(lineage),
            "network_sha256": net_hash,
            "attempts": selected,
        },
    )
    result = build_dataset(bundle, graph, run_root, [staged], target)
    disjoint_runs(result["rows"])
    version = (
        "traffic03c-v2-"
        + fingerprint(
            {
                "source": result["dataset_version"],
                "wrapper": sha256(Path(__file__)),
                "allowlist": SAFE_FEATURES,
            }
        )[:16]
    )
    panel_path = target / "features.parquet"
    temporary = target / "features.pending.parquet"
    panel = pq.read_table(panel_path)
    panel = panel.set_column(
        panel.schema.get_field_index("dataset_version"),
        "dataset_version",
        pa.array([version] * len(panel)),
    )
    pq.write_table(panel, temporary, compression="zstd")
    temporary.replace(panel_path)
    result["dataset_version"] = version
    result["file_sha256"][panel_path.name] = sha256(panel_path)
    write_json(target / "dataset.json", result)
    split_path = target / "split.json"
    split = json.loads(split_path.read_text(encoding="utf-8"))
    write_json(split_path, {**split, "version": version})
    write_json(
        target / "v2-registration.json",
        {
            "data_version": result["dataset_version"],
            "network_sha256": net_hash,
            "source_ledger_sha256": lineage,
            "new_plan_sha256": sha256(NEW_PLAN),
            "coverage_plan_sha256": sha256(COVERAGE_PLAN),
            "split_run_ids": stages,
            "legacy_test_excluded": sorted(legacy_test),
            "excluded_by_gate": rejected,
            "n_runs": len(selected),
            "safe_features": SAFE_FEATURES,
            "explicit_exclusions": [
                "demand_trips",
                "demand_profile",
                "profile_*",
                "time_sin",
                "time_cos",
                "synthetic_time_of_day_s as ML input",
                "targets and future measurements",
                "run_id/seed as predictors",
            ],
            "historical_median_clock": "origin minute of day for the historical median bucket",
            "horizons_s": [300, 900],
            "whole_run_holdout": True,
        },
    )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, default=ROOT / "outputs")
    parser.add_argument("--graph", type=Path, required=True)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    args = parser.parse_args()
    result = assemble(args.runs, args.bundle, args.graph, args.target)
    print(result["dataset_version"], result["panel_rows"], result["split_counts"])


if __name__ == "__main__":
    main()
