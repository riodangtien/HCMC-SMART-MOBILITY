"""Build finite, descriptive metrics for drift, ETA, fairness and resource use."""

import argparse
import math
import time
from pathlib import Path

import pandas as pd
from scipy.stats import ks_2samp, wasserstein_distance

from services.ai_engine.advanced_inference import ForecastEngine
from services.routing.eta import evaluate
from services.unified.catalog import FIXTURE
from services.unified.classification import current_state
from services.unified.common import (
    FORECAST_MODELS,
    PLAN,
    REPORT_METRICS,
    lines,
    read,
    sha256,
    write,
)
from services.unified.registry import registry


def shift(a, b):
    a, b = pd.Series(a, dtype=float), pd.Series(b, dtype=float)
    values = {
        "reference_n": int(a.notna().sum()),
        "comparison_n": int(b.notna().sum()),
        "reference_missing_n": int(a.isna().sum()),
        "comparison_missing_n": int(b.isna().sum()),
    }
    a, b = a.dropna(), b.dropna()
    if len(a) and len(b):
        values.update(
            reference_median=float(a.median()),
            comparison_median=float(b.median()),
            reference_p95=float(a.quantile(0.95)),
            comparison_p95=float(b.quantile(0.95)),
            ks_distance=float(ks_2samp(a, b).statistic),
            wasserstein=float(wasserstein_distance(a, b)),
        )
    return values


def fixture_data(root, work):
    contrast = []
    distribution = []
    for seed in (94201, 94202, 94203):
        prefix = root / f"{seed}-s0-fixture"
        baseline = pd.read_csv(prefix / "network-series.csv").set_index("time_s")

        def load(arm, seed=seed):
            return root / f"{seed}-{arm}"

        for arm in ("s1-fixture", "s2-fixture", "s3-dpla-off", "s3-fixture"):
            folder = load(arm)
            new = pd.read_csv(folder / "network-series.csv").set_index("time_s")
            a, b = baseline.align(new, join="inner", axis=0)
            for col in (
                "vehicle_seconds",
                "vehicle_metres_proxy",
                "queue_main_e",
                "queue_approach_e",
                "occupancy_main_e",
            ):
                distribution.append(
                    {
                        "seed": seed,
                        "network": FIXTURE,
                        "reference": "s0-fixture",
                        "comparison": arm,
                        "metric": col,
                        "matched_seconds": len(a),
                        **shift(a[col], b[col]),
                    }
                )
            for idx, name in (
                (0, "crossing_vehicles"),
                (1, "known_crossing_people"),
                (2, "priority_people"),
                (3, "unresolved"),
                (4, "missing_occupancy"),
                (5, "v_c"),
                (6, "priority_ratio"),
            ):

                def lane(path, idx=idx):
                    return {
                        r["time_s"]: r["actual"]["flows"][idx]
                        for r in lines(path / "lane-timeline.jsonl")
                        if r.get("actual", {}).get("flows")
                    }

                x, y = lane(prefix), lane(folder)
                seconds = sorted(x.keys() & y.keys())
                distribution.append(
                    {
                        "seed": seed,
                        "network": FIXTURE,
                        "reference": "s0-fixture",
                        "comparison": arm,
                        "metric": name,
                        "matched_seconds": len(seconds),
                        **shift([x[t] for t in seconds], [y[t] for t in seconds]),
                    }
                )

        def by_group(folder):
            return {r["group"]: r for r in read(folder / "group-kpis.json")["groups"]}

        s3 = by_group(load("s3-fixture"))
        for arm in ("s0-fixture", "s2-fixture", "s3-dpla-off"):
            before = by_group(load(arm))
            for group in sorted(before.keys() & s3.keys()):
                a, b = before[group], s3[group]
                cost = "person_delay_all_lower_bound_person_s"
                if a[cost] is None or b[cost] is None:
                    delta = None
                else:
                    delta = b[cost] - a[cost]
                contrast.append(
                    {
                        "seed": seed,
                        "baseline": arm,
                        "comparison": "s3-fixture",
                        "group": group,
                        "baseline_scheduled_vehicles": a["scheduled"],
                        "comparison_scheduled_vehicles": b["scheduled"],
                        "baseline_censored": a["censored"],
                        "comparison_censored": b["censored"],
                        "baseline_person_delay_lower_bound": a[cost],
                        "comparison_person_delay_lower_bound": b[cost],
                        "delta_person_delay_lower_bound": delta,
                        "occupancy_covered_baseline": a["occupancy_covered"],
                        "occupancy_covered_comparison": b["occupancy_covered"],
                        "status": "UNAVAILABLE"
                        if delta is None
                        else "ADVERSE_DESCRIPTIVE"
                        if delta > 0
                        else "NO_POSITIVE_OBSERVED_DELTA",
                    }
                )
    pd.DataFrame(distribution).to_csv(work / "fixture-drift.csv", index=False)
    pd.DataFrame(contrast).to_csv(work / "fairness-contrasts.csv", index=False)


def eta_data(prior, work):
    source = prior / "PHASE_03E2/work/evaluation"
    old = pd.read_csv(source / "trip-metrics.csv")
    output = []
    for (network, seed, load, arm, mode), group in old.loc[old.stage.eq("independent")].groupby(
        ["network_version", "seed", "load", "arm", "kind"]
    ):
        eta_group(
            output,
            group,
            "eta_error_s",
            "pretrip",
            network,
            "afternoon" if network == "van-thanh-v2" else "fixture-peak",
            seed,
            load,
            arm,
            mode,
        )
    fallback = []
    anomalies = []
    for path in sorted((work / "h15").glob("seed-*/*/routing-trips.csv")):
        run = read(path.parent / "manifest.json")
        table = pd.read_csv(path)
        for mode, group in table.groupby("vehicle_type"):
            for endpoint, col in (
                ("pretrip", "eta_error_s"),
                ("intrip_latest_per_trip", "updated_eta_error_s"),
            ):
                eta_group(
                    output,
                    group,
                    col,
                    endpoint,
                    "van-thanh-v2",
                    "afternoon",
                    run["seed"],
                    len(table),
                    path.parent.name,
                    mode,
                )
        counts = {}
        arrivals = table.set_index("vehicle_id")["actual_arrival_s"]
        for row in lines(path.parent / "route-events.jsonl"):
            if row["kind"] != "update_eta":
                continue
            for item in row["cost_items"]:
                key = item["source"]
                counts[key] = counts.get(key, 0) + 1
            actual = arrivals.get(row["vehicle"])
            if pd.notna(actual) and row.get("arrival_estimate_s") is not None:
                error = row["arrival_estimate_s"] - actual
                if abs(error) > 4500:
                    anomalies.append(
                        {
                            "seed": run["seed"],
                            "arm": path.parent.name,
                            "query_s": row["time_s"],
                            "signed_error_s": float(error),
                            "reason": row["reason"],
                        }
                    )
        fallback.extend(
            {
                "seed": run["seed"],
                "arm": path.parent.name,
                "cost_source": k,
                "uses_in_update_queries": n,
            }
            for k, n in counts.items()
        )
    pd.DataFrame(output).to_csv(work / "eta-by-scope.csv", index=False)
    pd.DataFrame(fallback).to_csv(work / "routing-cost-sources.csv", index=False)
    write(
        work / "eta-calibration.json",
        {
            "pretrip": {
                network: read(source / f"calibration-{network}.json")
                for network in ("van-thanh-v2", "departure-peak-fixture-v1")
            },
            "intrip": {"independent_calibration_runs": 0, "status": "BLOCKED", "interval": None},
            "rank_at_two_for_90_percent": math.ceil(3 * 0.9),
            "minimum_independent_runs_for_finite_rank": 9,
            "status": "BLOCKED_90_PERCENT_INTERVAL_AND_STABILITY",
            "extreme_query_errors_retained": anomalies,
            "historical_trip_table_sha256": sha256(source / "trip-metrics.csv"),
        },
    )


def eta_group(output, group, col, target, network, profile, seed, load, arm, mode):
    estimates = [
        {
            "eta_error_s": None if pd.isna(x) else float(x),
            "completed": bool(y),
            "eta_issued": bool(z),
        }
        for x, y, z in zip(
            group[col],
            group.completed,
            group.eta_issued if target == "pretrip" else group[col].notna(),
            strict=True,
        )
    ]
    output.append(
        {
            "network": network,
            "profile": profile,
            "seed": seed,
            "load": load,
            "arm": arm,
            "mode": mode,
            "eta_type": target,
            **evaluate(estimates),
        }
    )


def forecast_drift(work):
    p = REPORT_METRICS / "full-network-predictions.parquet"
    validation = FORECAST_MODELS / "validation-predictions.parquet"
    table = pd.concat([pd.read_parquet(path) for path in (p, validation)], ignore_index=True)
    cols = set(table.columns)
    if {"prediction_mps", "target_mps"} <= cols:
        table["signed_mps"] = table.prediction_mps - table.target_mps
    elif {"pred_mps", "target_mps"} <= cols:
        table["signed_mps"] = table.pred_mps - table.target_mps
    else:
        write(
            work / "forecast-drift-audit.json",
            {"status": "METRIC_SCHEMA_UNSUPPORTED", "observed_columns": sorted(cols)},
        )
        return
    out = []
    data = table.loc[table.model_id.eq("hist-gradient-boosting")]
    if "split" in data.columns:
        for h, grp in data.groupby("horizon_s"):
            a, b = (grp.loc[grp.split.eq(s), "signed_mps"] for s in ("validation", "test"))
            out.append(
                {"horizon_s": h, "reference": "validation", "comparison": "test", **shift(a, b)}
            )
    write(
        work / "forecast-drift-audit.json",
        {
            "test_sha256": sha256(p),
            "validation_sha256": sha256(validation),
            "rows": out,
            "causal_conclusion": False,
        },
    )


def benchmark(work):
    plan = read(PLAN)
    start = time.perf_counter()
    engine = ForecastEngine.load(
        FORECAST_MODELS, registry_id=plan["pinned_forecast_registry"], trusted_local=True
    )
    load_seconds = time.perf_counter() - start
    start = time.perf_counter()
    for _ in range(20000):
        current_state(5.0, 12.0, plan["classification"])
    write(
        work / "microbenchmarks.json",
        {
            "forecast_load_wall_s": load_seconds,
            "forecast_loaded_horizons_s": sorted(engine.loaded),
            "rule_calls": 20000,
            "rule_average_us": (time.perf_counter() - start) * 50,
            "methods": "local CPU wall clock, model load one invocation, rule mean 20000 calls",
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("prior", type=Path)
    args = parser.parse_args()
    write(
        args.work / "unified-model-registry.json",
        registry(args.prior, args.work / "classification"),
    )
    fixture_data(args.prior / "PHASE_03F2/work/independent", args.work)
    eta_data(args.prior, args.work)
    forecast_drift(args.work)
    benchmark(args.work)


if __name__ == "__main__":
    main()
