"""Read-only lineage, horizon feasibility and post-hoc correlations."""

import argparse
import json
import time
from pathlib import Path

import pandas as pd
import psutil
import pyarrow.parquet as pq
from scipy.stats import pearsonr, spearmanr

from scripts.prepare_network import sha256
from scripts.run_phase03e2 import FIXTURE, V2, lines, load
from scripts.run_smoke import ROOT, write_json


def sources(previous, out):
    p02 = ROOT / "outputs/phase02-s0-1000"
    p03ab = ROOT / "outputs/phase03ab-dataset-v1"
    p03c = ROOT / "outputs/phase03c-dataset-v2"
    p03d = ROOT / "outputs/phase03d-pilot/phase03d-afternoon-fixed"
    p03e0 = previous / "PHASE_03E0/work/independent/morning-500-83211-fixed"
    p03e1 = (
        previous
        / "PHASE_03E1/work/independent/route-choice-fixture-v1"
        / "route-choice-fixture-v1-160-85111-R2-p75-c50"
    )
    p03e2 = previous / "PHASE_03E2/work/independent/van-thanh-v2/van-thanh-v2-independent-86121-D0"
    samples = [
        (
            "02",
            p02,
            ["manifest.json", "trips.csv", "edge-series.csv", "queue-series.csv"],
            "S0 trips, edges, queues; historical comparator only",
        ),
        (
            "03AB",
            p03ab,
            ["dataset.json", "split.json", "features.parquet"],
            "superseded feature dataset, not merged",
        ),
        (
            "03C",
            p03c,
            ["dataset.json", "split.json", "features.parquet"],
            "forecast feasibility only, no fitting or HistGB replacement",
        ),
        (
            "03D",
            p03d,
            [
                "manifest.json",
                "trips.csv",
                "edge-series.csv",
                "queue-series.csv",
                "signal-timeline.jsonl",
            ],
            "single-site state and queue context; untreated network only for standalone audit",
        ),
        (
            "03E.0",
            p03e0,
            [
                "manifest.json",
                "trips.csv",
                "junctions/C0/signal-timeline.jsonl",
                "junctions/C0/closed-minutes.jsonl",
            ],
            "synthetic three-site comparator; separate network, no V2 concatenation",
        ),
        (
            "03E.1",
            p03e1,
            ["manifest.json", "routing-trips.csv", "routing-edges.csv", "route-events.jsonl"],
            "synthetic routing response is post-treatment, not predictor",
        ),
        (
            "03E.2",
            p03e2,
            ["manifest.json", "trips.csv", "edges.csv", "schedule-decisions.jsonl", "queues.jsonl"],
            "core D0 blocks and separate D3 post-hoc",
        ),
    ]
    rows = []
    for phase, path, names, use in samples:
        manifest_file = path / ("dataset.json" if phase in ("03AB", "03C") else "manifest.json")
        m = load(manifest_file)
        network = (
            m.get("network_version")
            or m.get("data_source", {}).get("network_version")
            or (
                "van-thanh-v2"
                if phase in ("03AB", "03C")
                else "synthetic-chain-v1"
                if phase == "03E.0"
                else None
            )
        )
        dataset = m.get("dataset_version") or m.get("run_id", path.name)
        for name in names:
            f = path / name
            if not f.is_file():
                rows.append(
                    {
                        "phase": phase,
                        "dataset_id": dataset,
                        "file": name,
                        "data_class": "UNVERIFIED",
                        "use": "not present at audited path",
                        "network": network,
                    }
                )
                continue
            row = {
                "phase": phase,
                "dataset_id": dataset,
                "file": name,
                "sha256": sha256(f),
                "bytes": f.stat().st_size,
                "network": network,
                "network_sha256": m.get("network_sha256"),
                "run_id": m.get("run_id"),
                "seed": m.get("seed"),
                "run_steps": m.get("steps"),
                "data_class": "SIMULATED",
                "demand_class": "SYNTHETIC",
                "use": use,
                "lineage": manifest_file.name,
            }
            if f.suffix == ".csv":
                data = pd.read_csv(f, low_memory=False)
                time_col = next(
                    (k for k in ("end_s", "time_s", "schedule_s", "original_s") if k in data), None
                )
                row.update(
                    rows=len(data),
                    schema=json.dumps(list(data.columns)),
                    missing_counts=json.dumps(data.isna().sum().to_dict()),
                    time_field=time_col,
                    min_s=data[time_col].min() if time_col else None,
                    max_s=data[time_col].max() if time_col else None,
                )
            elif f.suffix == ".parquet":
                pf = pq.ParquetFile(f)
                row.update(
                    rows=pf.metadata.num_rows,
                    schema=json.dumps(pf.schema.names),
                    missing_counts=(
                        "nullable schema; forecast feasibility counts selected columns"
                    ),
                )
            elif f.suffix == ".jsonl":
                records = list(lines(f))
                time_col = next(
                    (
                        k
                        for k in ("time_s", "sim_time_s", "original_s")
                        if records and k in records[0]
                    ),
                    None,
                )
                times = (
                    [r.get(time_col) for r in records if r.get(time_col) is not None]
                    if time_col
                    else []
                )
                row.update(
                    rows=len(records),
                    schema=json.dumps(sorted({k for r in records for k in r})),
                    time_field=time_col,
                    min_s=min(times) if times else None,
                    max_s=max(times) if times else None,
                    missing_counts=json.dumps(
                        {
                            k: sum(r.get(k) is None for r in records)
                            for k in sorted({key for r in records for key in r})
                        }
                    ),
                )
            rows.append(row)
    for tag, use in (
        ("OBSERVED", "OSM topology is documented input, not field-observed traffic."),
        ("SURVEY", "No human survey data admitted."),
        ("ILLUSTRATIVE", "Word results and visual references excluded from fitting."),
        ("UNVERIFIED", "Capacity and incident class remain unknown."),
        (
            "SYNTHETIC",
            "E2 OD/flexibility/participation assumptions generated in simulation system.",
        ),
    ):
        rows.append(
            {
                "phase": "cross-source-audit",
                "dataset_id": tag.lower(),
                "data_class": tag,
                "use": use,
            }
        )
    pd.DataFrame(rows).to_csv(out / "historical-source-audit.csv", index=False)


def horizons(out):
    begin = time.perf_counter()
    path = ROOT / "outputs/phase03c-dataset-v2/features.parquet"
    meta = load(path.parent / "dataset.json")
    actual = sha256(path)
    if actual != meta["file_sha256"][path.name]:
        raise ValueError("horizon_source_hash_mismatch")
    cols = [
        "run_id",
        "split",
        "random_seed",
        "demand_profile",
        "edge_id",
        "end_s",
        "speed_mps",
        "speed_lag_1",
        "speed_lag_2",
        "speed_lag_3",
    ]
    frame = pd.read_parquet(path, columns=cols)
    exact = ["run_id", "edge_id", "end_s"]
    if frame.duplicated(exact).any():
        raise ValueError("duplicate_forecast_state")
    presence = frame.groupby(
        ["run_id", "split", "random_seed", "demand_profile"], as_index=False
    ).agg(first_s=("end_s", "min"), last_s=("end_s", "max"), panel_rows=("edge_id", "size"))
    base = frame.loc[frame["speed_mps"].notna()].copy()
    base["has_history"] = base[["speed_lag_1", "speed_lag_2", "speed_lag_3"]].notna().all(axis=1)
    tags = ["run_id", "split", "random_seed", "demand_profile"]
    records = []
    for horizon in (300, 900, 1800, 3600):
        shifted = base.loc[:, exact].copy()
        shifted["end_s"] -= horizon
        joined = base.merge(
            shifted.assign(has_target=True), on=exact, how="left", validate="one_to_one"
        )
        joined["has_target"] = joined["has_target"].eq(True)
        joined["has_both"] = joined["has_target"] & joined["has_history"]
        for group, table in joined.groupby(tags):
            records.append(
                {
                    **dict(zip(tags, group, strict=True)),
                    "horizon_s": horizon,
                    "origins_with_speed": len(table),
                    "origins_with_3_lags": int(table["has_history"].sum()),
                    "matched": int(table["has_target"].sum()),
                    "matched_and_lags": int(table["has_both"].sum()),
                    "matched_edges": table.loc[table["has_target"], "edge_id"].nunique(),
                }
            )
    counts = pd.DataFrame(records).merge(presence, on=tags, validate="many_to_one")
    counts["coverage"] = counts["matched"] / counts["origins_with_speed"]
    counts.to_csv(out / "horizon-by-run.csv", index=False)
    subset = counts.groupby(["split", "horizon_s"], as_index=False).agg(
        origins=("origins_with_speed", "sum"),
        matched=("matched", "sum"),
        with_3_lags=("matched_and_lags", "sum"),
        matched_runs=("matched", lambda s: int(s.gt(0).sum())),
        runs=("run_id", "size"),
    )
    subset["coverage"] = subset["matched"] / subset["origins"]
    subset.to_csv(out / "horizon-by-split.csv", index=False)
    write_json(
        out / "horizon-audit.json",
        {
            "dataset_version": meta["dataset_version"],
            "dataset_sha256": actual,
            "source_rows": len(frame),
            "cpu_wall_s": time.perf_counter() - begin,
            "process_rss_at_end_bytes": psutil.Process().memory_info().rss,
            "label_rule": (
                "Exact closed minute t+h in the same run and edge; current speed exists. "
                "Additional filter reports all three causal speed lags."
            ),
            "minimum_observation_span_min_by_horizon": {"1800": 34, "3600": 64},
            "holdout_status": (
                "Historical audit only. Future model requires new seed-level heldout runs."
            ),
        },
    )


def correlations(previous, out, datasets):
    rows = []

    def assess(run, name, frame, x, y, method, scope):
        g = frame[[x, y]].dropna()
        if len(g) < 4 or min(g[x].nunique(), g[y].nunique()) < 2:
            val = None
        else:
            val = float((pearsonr if method == "pearson" else spearmanr)(g[x], g[y]).statistic)
        rows.append(
            {
                "run_id": run,
                "network": name,
                "left": x,
                "right": y,
                "method": method,
                "pairs": len(g),
                "association": val,
                "scope": scope,
                "inference": "none; within-run dependence",
            }
        )

    for graph in (FIXTURE, V2):
        for seed in (86121, 86122):
            run = f"{graph}-independent-{seed}-D3"
            path = previous / "PHASE_03E2/work/independent" / graph / run
            data = pd.read_csv(path / "trips.csv")
            decisions = pd.DataFrame(
                {"trip_id": x["trip_id"], "original_distance_m": x["baseline"]["distance_m"]}
                for x in lines(path / "schedule-decisions.jsonl")
            )
            data = data.merge(decisions, on="trip_id", validate="one_to_one")
            data["abs_shift_s"] = data["schedule_shift_s"].abs()
            compare = [
                ("flex_minutes", "abs_shift_s", "spearman"),
                ("original_distance_m", "actual_travel_s", "spearman"),
                ("participant", "generalized_lower_bound_s", "pearson"),
            ]
            if graph == FIXTURE:
                data["planned_peak"] = data["original_s"].between(2260, 2650, inclusive="left")
                compare.append(("planned_peak", "actual_travel_s", "pearson"))
            for x, y, f in compare:
                assess(run, graph, data, x, y, f, "post-hoc D3; binary Pearson is point-biserial")
    b = pd.read_csv(datasets / "B-long-panel.csv", dtype={"entity_id": str})
    q = pd.read_csv(datasets / "B-queue-auxiliary.csv", dtype={"junction_id": str})
    q = q.loc[q["coverage_fraction"].eq(1)].assign(bin_s=lambda x: x["time_s"] // 600 * 600)
    grouped = q.groupby(["run_id", "junction_id", "bin_s"], as_index=False)[
        "halted_observed_edges"
    ].mean()
    for key, table in b.merge(
        grouped,
        left_on=["run_id", "entity_id", "bin_s"],
        right_on=["run_id", "junction_id", "bin_s"],
    ).groupby("run_id"):
        assess(
            key,
            V2,
            table,
            "halted_observed_edges",
            "speed_mps",
            "spearman",
            "fully covered incoming-edge samples, no queue length inference",
        )
    pd.DataFrame(rows).to_csv(out / "posthoc-correlations.csv", index=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous_outputs", type=Path)
    parser.add_argument("datasets", type=Path)
    parser.add_argument("output", type=Path)
    a = parser.parse_args()
    a.output.mkdir(parents=True)
    sources(a.previous_outputs, a.output)
    horizons(a.output)
    correlations(a.previous_outputs, a.output, a.datasets)


if __name__ == "__main__":
    main()
