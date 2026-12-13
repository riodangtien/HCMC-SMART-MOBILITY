"""Pair an S0/S1 pilot by unchanged SUMO inputs and audit the realized timeline."""

import argparse
from collections import defaultdict
from pathlib import Path

import pandas as pd

from scripts.prepare_network import sha256
from scripts.run_signal_experiment import PLAN, read_json, recorded
from scripts.run_smoke import write_json

NETWORK_KPI = (
    "duration_mean_s",
    "duration_median_s",
    "duration_p95_s",
    "waiting_mean_s_departed",
    "waiting_p95_s_departed",
    "mean_all_scheduled_system_time_lower_bound_s",
    "total_time_loss_s",
    "queue_p95_m",
    "queue_max_m",
    "completed_vehicles",
    "throughput_veh_h",
    "network_speed_mps",
    "completion_rate",
    "unfinished_vehicles",
    "never_departed_vehicles",
    "teleport_starts",
    "collision_vehicle_involvements",
    "safety_violations",
    "starvation_wait_proxy_events",
    "spillback_proxy_events",
    "phase_transitions",
    "fallbacks",
    "decision_latency_p95_ms",
)


def quantile(data, q=0.95):
    return None if data.dropna().empty else float(data.quantile(q))


def mean(data):
    return None if data.dropna().empty else float(data.mean())


def frame_sum(data):
    return None if data.dropna().empty else float(data.sum())


def for_run(root, manifest, site):
    run = manifest["run_id"]
    case = manifest.get("case")
    policy = manifest.get("control_policy")
    directory = root / run
    tags = {
        "run_id": run,
        "scenario_id": manifest["scenario_id"],
        "case": case,
        "policy": policy,
        "seed": manifest["seed"],
        "profile": manifest["demand"]["profile"],
        "trips": manifest["demand"]["trips"],
        "junction_id": site["id"],
    }
    signal = manifest.get("signal", {})
    summary = {
        **tags,
        **(manifest["kpi"] or {}),
        **signal,
        "status": manifest["status"],
        "runtime_seconds": manifest["runtime_seconds"],
        "steps_per_wall_s": manifest["steps_per_wall_s"],
        "steps": manifest["steps"],
        "sumo_rss_peak_bytes": manifest["resources"]["sumo_sampled_rss_max_bytes"],
        "host_ram_min_bytes": manifest["resources"]["host_available_min_bytes"],
        "output_bytes_without_manifest": manifest["output_bytes_without_manifest"],
        "config_sha256": manifest["config_sha256"],
        "errors": "|".join(manifest["errors"]),
    }
    decisions = recorded(directory / "decisions.jsonl")
    reasons = defaultdict(int)
    for row in decisions:
        reasons[row["approval"]["reason"]] += 1
    reason_rows = [{**tags, "reason": key, "n": value} for key, value in sorted(reasons.items())]
    if manifest["status"] != "completed":
        return summary, [], [], [], [], reason_rows

    trip = pd.read_parquet(directory / "trips.parquet")
    queues = pd.read_parquet(directory / "queue-series.parquet")
    edges = pd.read_parquet(directory / "edge-series.parquet")
    summary.update(
        waiting_mean_s_departed=mean(trip.waiting_s),
        waiting_p95_s_departed=quantile(trip.waiting_s),
        queue_p95_m=quantile(queues.queue_max_m),
        throughput_veh_h=manifest["kpi"]["completed_vehicles"] * 3600 / manifest["steps"],
        fallback_rate=signal.get("fallbacks", 0) / signal["decisions"],
    )
    by_vehicle = []
    for kind, sub in trip.groupby("vehicle_type"):
        by_vehicle.append(
            {
                **tags,
                "vehicle_type": kind,
                "scheduled": len(sub),
                "completed": int(sub.completed.sum()),
                "mean_wait_s_departed": mean(sub.waiting_s),
                "p95_wait_s_departed": quantile(sub.waiting_s),
                "mean_time_lower_bound_s": mean(sub.system_time_lower_bound_s),
                "duration_mean_s_completed": mean(sub.duration_s),
            }
        )
    incoming = {
        link["from_lane"]: link["from_edge"] for group in site["links"].values() for link in group
    }
    lane_rows = []
    for decision in decisions:
        for lane, edge in incoming.items():
            queue = decision["lanes"].get(lane, {})
            wait = queue.get("waiting_s")
            count = queue.get("count")
            lane_rows.append(
                {
                    **tags,
                    "time_s": decision["time_s"],
                    "lane_id": lane,
                    "incoming_edge_id": edge,
                    "phase": decision["phase"],
                    "queue_veh": queue.get("halting"),
                    "e2_jam_veh": queue.get("e2_jam"),
                    "vehicle_count": count,
                    "lane_waiting_s": wait,
                    "mean_wait_s_present": wait / count if count and wait is not None else None,
                    "arrived_observed_count": queue.get("arrived_observed_count"),
                    "left_observed_count": queue.get("left_observed_count"),
                    "occupancy_pct": queue.get("occupancy_pct"),
                }
            )
    phase_trace = [{**tags, **row} for row in recorded(directory / "signal-timeline.jsonl")]
    network = edges.loc[edges.speed_mps.notna()].copy()
    network["total_speed_weighted"] = network.speed_mps * network.vehicle_seconds
    minute = network.groupby("end_s", as_index=False)[
        ["total_speed_weighted", "vehicle_seconds"]
    ].sum()
    minute["network_speed_mps"] = minute.total_speed_weighted / minute.vehicle_seconds
    for key, value in tags.items():
        minute[key] = value
    return summary, by_vehicle, lane_rows, phase_trace, minute.to_dict("records"), reason_rows


def pair_metrics(summary, manifests):
    by_id = {r["run_id"]: r for r in manifests}
    rows = []
    for case_id, part in summary.groupby("case"):
        indexed = part.set_index("policy")
        for left, right in (
            ("fixed", "actuated"),
            ("fixed", "pressure"),
            ("fixed", "forecast-on"),
            ("forecast-off", "forecast-on"),
            ("pressure", "forecast-off"),
        ):
            a, b = indexed.loc[left], indexed.loc[right]
            first, second = by_id[a.run_id], by_id[b.run_id]
            for key in (
                "config_sha256",
                "max_steps",
                "network_sha256",
                "input_sha256",
                "seed",
                "signal_protocol_sha256",
                "sumo_version",
            ):
                if first[key] != second[key]:
                    raise ValueError(f"Paired control inputs differ for {case_id}: {key}")
            for metric in NETWORK_KPI:
                x, y = a[metric], b[metric]
                observed = pd.notna(x) and pd.notna(y)
                rows.append(
                    {
                        "case": case_id,
                        "seed": a.seed,
                        "profile": a.profile,
                        "trips": a.trips,
                        "reference": left,
                        "candidate": right,
                        "metric": metric,
                        "reference_value": x,
                        "candidate_value": y,
                        "delta": y - x if observed else None,
                        "delta_pct": 100 * (y - x) / x if observed and x else None,
                    }
                )
    return pd.DataFrame(rows)


def direction_metrics(trajectory):
    rows = []
    keys = ["run_id", "case", "policy", "seed", "profile", "trips", "incoming_edge_id"]
    for info, group in trajectory.groupby(keys):
        # This is a lane-sample distribution; approaching lanes are not duplicated into turns.
        rows.append(
            dict(zip(keys, info, strict=True))
            | {
                "observations": len(group),
                "missing_queue_samples": int(group.queue_veh.isna().sum()),
                "queue_mean_veh": mean(group.queue_veh),
                "queue_p95_veh": quantile(group.queue_veh),
                "e2_jam_p95_veh": quantile(group.e2_jam_veh),
                "sampled_wait_mean_s_per_present_vehicle": mean(group.mean_wait_s_present),
                "sampled_wait_p95_s_per_present_vehicle": quantile(group.mean_wait_s_present),
                "last_observed_lane_entries": frame_sum(
                    group.groupby("lane_id").arrived_observed_count.last()
                ),
                "last_observed_lane_exits": frame_sum(
                    group.groupby("lane_id").left_observed_count.last()
                ),
            }
        )
    return pd.DataFrame(rows)


def forecast_quality(directory, main_runs):
    data, metrics = [], []
    for run in main_runs:
        rows = recorded(directory / run["run_id"] / "closed-minutes.jsonl")
        minute_map = {row["time_s"]: row["metrics"] for row in rows}
        policy = run["control_policy"]
        for row in rows:
            second = row["time_s"]
            for edge, forecast in row["forecasts"].items():
                for horizon, col, label in (
                    (300, "h5_mps", "status"),
                    (900, "h15_mps", "h15_status"),
                ):
                    next_interval = minute_map.get(second + horizon, {}).get(edge)
                    data.append(
                        {
                            "run_id": run["run_id"],
                            "case": run["case"],
                            "policy": policy,
                            "seed": run["seed"],
                            "edge_id": edge,
                            "time_s": second,
                            "horizon_s": horizon,
                            "status": forecast.get(label),
                            "used_h5": forecast.get("used", False),
                            "inside_train_envelope": forecast.get("inside_train_envelope"),
                            "origin_speed_mps": forecast.get("speed_origin_mps"),
                            "prediction_speed_mps": forecast.get(col),
                            "target_speed_mps": next_interval.get("speed_mps")
                            if next_interval
                            else None,
                            "reason": forecast.get("reason"),
                        }
                    )
        for row in rows:
            for edge, current in row["metrics"].items():
                if edge in ("1508462063", "1416277570") and current is not None:
                    metrics.append(
                        {
                            "run_id": run["run_id"],
                            "case": run["case"],
                            "policy": policy,
                            "seed": run["seed"],
                            "edge_id": edge,
                            "time_s": row["time_s"],
                            **current,
                        }
                    )
    dataset = pd.DataFrame(data)
    scores = []
    for horizon, subset in (
        dataset.dropna(subset=["target_speed_mps", "origin_speed_mps", "prediction_speed_mps"])
        .loc[dataset.status.eq("AVAILABLE")]
        .groupby("horizon_s")
    ):
        actual = subset.target_speed_mps
        scores.append(
            {
                "horizon_s": horizon,
                "n": len(subset),
                "histgb_mae_kmh": float((subset.prediction_speed_mps - actual).abs().mean() * 3.6),
                "persistence_mae_kmh": float((subset.origin_speed_mps - actual).abs().mean() * 3.6),
                "runs_with_matched_labels": int(subset.run_id.nunique()),
            }
        )
    return dataset, pd.DataFrame(metrics), scores


def replay_checks(directory, primary, replica):
    key = primary["run_id"]
    other = replica["run_id"]
    match = {
        field: primary[field] == replica[field]
        for field in ("input_sha256", "config_sha256", "kpi", "steps")
    }
    for name in ("demand.rou.xml", "signal-timeline.jsonl", "closed-minutes.jsonl"):
        match[name] = sha256(directory / key / name) == sha256(directory / other / name)
    a = recorded(directory / key / "decisions.jsonl")
    b = recorded(directory / other / "decisions.jsonl")

    def normalized(records):
        return [
            {
                col: value
                for col, value in row.items()
                if col not in ("decision_latency_ms", "run_id")
            }
            for row in records
        ]

    match["decisions_without_runtime_and_id"] = normalized(a) == normalized(b)
    return {
        "status": "PASS" if all(match.values()) else "FAIL",
        "checks": match,
        "original": key,
        "repeat": other,
        "decision_count": len(a),
    }


def forecast_intervention(directory, manifests):
    by_key = {(row["case"], row["control_policy"]): row["run_id"] for row in manifests}
    checks = []
    for case in dict.fromkeys(row["case"] for row in manifests):
        off, on = (directory / by_key[(case, policy)] for policy in ("forecast-off", "forecast-on"))
        a, b = [{r["time_s"]: r for r in recorded(run / "decisions.jsonl")} for run in (off, on)]
        times = a.keys() & b.keys()
        checks.append(
            {
                "case": case,
                "aligned_decisions": len(times),
                "target_changed": sum(
                    a[t]["proposal"]["target_green_s"] != b[t]["proposal"]["target_green_s"]
                    for t in times
                ),
                "approved_remaining_changed": sum(
                    a[t]["approval"]["remaining_s"] != b[t]["approval"]["remaining_s"]
                    for t in times
                ),
                "realized_timeline_identical": sha256(off / "signal-timeline.jsonl")
                == sha256(on / "signal-timeline.jsonl"),
                "kpi_identical": sha256(off / "kpi.json") == sha256(on / "kpi.json"),
            }
        )
    return checks


def evaluate(directory, output):
    experiment = read_json(directory / "experiment.json")
    if experiment["status"] not in ("executed", "replay_failed"):
        raise ValueError("Collect a completed or replay-failed registered experiment first.")
    protocol = read_json(PLAN)
    if experiment["plan_sha256"] != sha256(PLAN):
        raise ValueError("Registered protocol bytes changed.")
    site = next(
        s
        for s in read_json(directory / "signal-network-audit.json")["sites"]
        if s["id"] == protocol["junction"]
    )
    for row in experiment["runs"]:
        case = next(c for c in protocol["cases"] if c["seed"] == row["seed"])
        row["case"] = case["id"]
    results = [for_run(directory, row, site) for row in experiment["runs"]]
    combined = [
        pd.DataFrame([r for item in parts for r in (item if isinstance(item, list) else [item])])
        for parts in zip(*results, strict=True)
    ]
    summary, types, trajectory, timeline, network, reasons = combined
    pairs = pair_metrics(summary, experiment["runs"])
    by_dir = direction_metrics(trajectory)
    forecast, observed, scores = forecast_quality(directory, experiment["runs"])
    original = next(
        r
        for r in experiment["runs"]
        if r["case"] == protocol["additional_replay"]["case"]
        and r["control_policy"] == protocol["additional_replay"]["policy"]
    )
    replay = replay_checks(directory, original, experiment["replay_run"])
    output.mkdir(parents=True, exist_ok=False)
    for name, frame in (
        ("run-kpis", summary),
        ("by-vehicle", types),
        ("approach-observer", trajectory),
        ("signal-timeline", timeline),
        ("network-speed", network),
        ("decision-reasons", reasons),
        ("paired-deltas", pairs),
        ("by-approach", by_dir),
        ("forecast-shift", forecast),
        ("observed-minutes", observed),
    ):
        frame.to_csv(output / f"{name}.csv", index=False)
    write_json(output / "forecast-hindcast.json", scores)
    write_json(
        output / "forecast-intervention-check.json",
        forecast_intervention(directory, experiment["runs"]),
    )
    write_json(output / "reproducibility.json", replay)
    print("EVALUATED", len(summary), "runs", replay["status"])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pilot", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    evaluate(args.pilot, args.output)


if __name__ == "__main__":
    main()
