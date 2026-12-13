"""Paired fixture effects, movement observability, subgroup KPI and replay integrity."""

import json
from collections import Counter

import numpy as np
import pandas as pd

from scripts.audit_phase03e0 import csv, rows
from scripts.run_phase03e0 import PLAN, SITES, verify
from scripts.run_smoke import write_json
from services.simulation.kpi import edge_table


def metric_tables(run, manifest, plan):
    kpi = json.loads((run / "kpi.json").read_text(encoding="utf-8"))
    trips = pd.read_csv(run / "trips.csv")
    eligible = trips["completed"]
    edges = edge_table(run / "edge-metrics.xml")
    weighted_speed = (edges["speed_mps"] * edges["vehicle_seconds"]).sum()
    exposure = edges.loc[edges["speed_mps"].notna(), "vehicle_seconds"].sum()
    fields = {
        k: manifest[k] for k in ("run_id", "stage", "profile", "load", "seed", "policy", "fault")
    }
    throughput = kpi["completed"] * 3600 / manifest["steps"]
    kpi.update(
        {
            "completion_rate": kpi["completed"] / kpi["scheduled"],
            "network_speed_mps": weighted_speed / exposure if exposure else None,
            "throughput_veh_h": throughput,
            "actual_travel_mean_s": trips.loc[eligible, "duration_s"].mean(),
            "waiting_mean_s": trips["waiting_s"].mean(),
            "time_loss_p95_s_completed": trips.loc[eligible, "time_loss_s"].quantile(0.95),
            "scheduled_to_arrival_p95_s": trips.loc[eligible, "system_time_lower_bound_s"].quantile(
                0.95
            ),
            "undeparted": sum(g["undeparted"] for g in kpi["by_class"].values()),
            "unfinished": sum(g["unfinished"] for g in kpi["by_class"].values()),
        }
    )
    by_class = []
    for name, class_kpi in kpi.pop("by_class").items():
        class_kpi["weighted_person_delay_s"] = (
            class_kpi["person_delay_s"] * plan["sensitivity_weights"][name]
        )
        group = trips.loc[trips["vehicle_type"].eq(name)]
        by_class.append(
            {
                **fields,
                "vehicle_type": name,
                **class_kpi,
                "waiting_mean_s": group["waiting_s"].mean(),
                "actual_travel_mean_s": group["duration_s"].mean(),
                "p95_scheduled_to_arrival_s": group.loc[
                    group["completed"], "system_time_lower_bound_s"
                ].quantile(0.95),
            }
        )
    kpi["weighted_person_delay_s"] = sum(g["weighted_person_delay_s"] for g in by_class)
    capacity = [{**fields, **record} for record in kpi.pop("synthetic_capacity")]
    kpi.pop("delay_bound")
    site_rows = []
    lane_rows = []
    for site, signal in manifest["signals"].items():
        path = run / "junctions" / site / "decisions.jsonl"
        in_lanes = {
            v for row in capacity if row["junction_id"] == site for v in [row["edge"] + "_0"]
        }
        samples = list(rows(path))
        statuses = Counter(
            record["fallback_reason"] for record in samples if record["fallback_reason"]
        )
        fallback = Counter(
            record["proposal"]["reason"].split(":")[-1]
            for record in samples
            if ":" in record["proposal"]["reason"]
        )
        site_rows.append(
            {
                **fields,
                "junction_id": site,
                **signal,
                "traci_fallback_reasons": json.dumps(statuses),
                "forecast_contrast_reasons": json.dumps(fallback),
            }
        )
        for lane in sorted(in_lanes):
            lane_series = [
                r["lanes"][lane] for r in samples if r["lanes"][lane]["halting"] is not None
            ]
            halt = [item["halting"] for item in lane_series]
            if halt:
                lane_rows.append(
                    {
                        **fields,
                        "junction_id": site,
                        "incoming_lane": lane,
                        "direction": "arterial" if lane.startswith("a") else "cross",
                        "samples": len(halt),
                        "halted_count_p95": np.quantile(halt, 0.95),
                        "halted_count_max": max(halt),
                        "queue_m_proxy_p95": np.quantile(halt, 0.95) * 7.5,
                        "queue_m_proxy_max": max(halt) * 7.5,
                        "lane_waiting_sum_mean_s": np.mean([q["waiting_s"] for q in lane_series]),
                    }
                )
    return {**fields, **kpi}, by_class, capacity, site_rows, lane_rows


def forecast_rows(run, manifest, audit, plan):
    result = []
    for site in audit["sites"]:
        path = run / "junctions" / site["id"] / "closed-minutes.jsonl"
        minute = {r["time_s"]: r for r in rows(path)}
        phase = {r["time_s"]: r["phase"] for r in rows(path.with_name("signal-timeline.jsonl"))}
        for idx, links in site["links"].items():
            for movement in links:
                edge = movement["to_edge"]
                for t, record in minute.items():
                    origin = record["metrics"].get(edge)
                    supported = bool(
                        origin
                        and origin["vehicle_count_mean"] * 60
                        >= plan["forecast"]["minimum_vehicle_samples"]
                    )
                    for horizon in plan["forecast"]["evaluation_horizons_min"]:
                        target = minute.get(t + 60 * horizon, {}).get("metrics", {}).get(edge)
                        result.append(
                            {
                                "run_id": manifest["run_id"],
                                "seed": manifest["seed"],
                                "profile": manifest["profile"],
                                "load": manifest["load"],
                                "policy": manifest["policy"],
                                "site": site["id"],
                                "link": int(idx),
                                "edge": edge,
                                "time_s": t,
                                "actual_phase": phase[t],
                                "horizon_min": horizon,
                                "supported": supported,
                                "prediction_speed_mps": origin["speed_mps"] if supported else None,
                                "target_speed_mps": target["speed_mps"] if target else None,
                            }
                        )
    return result


def contrast_rows(run_off, run_on):
    results = []
    for site in SITES:
        off = run_off / "junctions" / site
        on = run_on / "junctions" / site
        decisions = {
            p: {r["time_s"]: r for r in rows(d / "decisions.jsonl")}
            for p, d in (("off", off), ("on", on))
        }
        t0 = {r["time_s"]: r["lamps"] for r in rows(off / "signal-timeline.jsonl")}
        t1 = {r["time_s"]: r["lamps"] for r in rows(on / "signal-timeline.jsonl")}
        matched = decisions["off"].keys() & decisions["on"].keys()
        same_state = [
            t
            for t in matched
            if all(
                decisions["off"][t][k] == decisions["on"][t][k]
                for k in ("phase", "spent_s", "lamps", "lanes")
            )
        ]
        results.append(
            {
                "off": run_off.name,
                "on": run_on.name,
                "junction_id": site,
                "matched_decisions": len(matched),
                "same_feedback_state": len(same_state),
                "target_changed_at_same_feedback": sum(
                    decisions["off"][t]["proposal"]["target_green_s"]
                    != decisions["on"][t]["proposal"]["target_green_s"]
                    for t in same_state
                ),
                "approval_changed_at_same_feedback": sum(
                    decisions["off"][t]["approval"]["remaining_s"]
                    != decisions["on"][t]["approval"]["remaining_s"]
                    for t in same_state
                ),
                "forecast_differentiating_proposals": sum(
                    "persistence_h5_phase_contrast" in r["proposal"]["reason"]
                    for r in decisions["on"].values()
                ),
                "matched_timeline_seconds": len(t0.keys() & t1.keys()),
                "different_actual_lamp_seconds": sum(t0[t] != t1[t] for t in t0.keys() & t1.keys()),
            }
        )
    return results


def pilot(work, output):
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    audit = json.loads((work / "fixture/audit.json").read_text(encoding="utf-8"))
    all_runs, fairness, capacity, by_site, by_lane, forecast, integrity = [], [], [], [], [], [], []
    pair_candidates = {}
    for stage in ("development", "validation", "independent", "faults"):
        folder = work / stage
        if not folder.exists():
            continue
        for path in sorted(folder.glob("*/manifest.json")):
            item = json.loads(path.read_text(encoding="utf-8"))
            run = path.parent
            integrity.append(verify(run))
            if item["status"] != "completed":
                continue
            kpi, group, vc, sites, lanes = metric_tables(run, item, plan)
            all_runs.append(
                {
                    **kpi,
                    **item["resources"],
                    "wall_s": item["wall_s"],
                    "bytes": item["bytes"],
                    "steps": item["steps"],
                    "steps_per_wall_s": item["steps"] / item["wall_s"],
                    "demand_sha256": item["input_sha256"]["demand.rou.xml"],
                }
            )
            fairness.extend(group)
            capacity.extend(vc)
            by_site.extend(sites)
            by_lane.extend(lanes)
            if stage == "independent":
                if item["policy"] in ("fixed", "forecast-on"):
                    forecast.extend(forecast_rows(run, item, audit, plan))
                key = tuple(item[k] for k in ("profile", "load", "seed"))
                pair_candidates.setdefault(key, {})[item["policy"]] = run
    for name, records in (
        ("fixture-run-kpis", all_runs),
        ("fixture-fairness", fairness),
        ("fixture-capacity", capacity),
        ("fixture-controller", by_site),
        ("fixture-lanes", by_lane),
        ("fixture-forecast-observations", forecast),
    ):
        csv(output / f"{name}.csv", records)
    report = pd.DataFrame(all_runs)
    if not report.empty:
        keys = ["profile", "load", "seed"]
        independent = report.loc[report["stage"].eq("independent")]
        result = []
        for reference, comparator in (
            ("fixed", ["actuated", "pressure", "forecast-off", "forecast-on"]),
            ("forecast-off", ["forecast-on"]),
        ):
            control = independent.loc[independent["policy"].eq(reference)]
            treated = independent.loc[independent["policy"].isin(comparator)]
            pair = treated.merge(control, on=keys, suffixes=("", "_ref"), validate="many_to_one")
            for row in pair.to_dict("records"):
                if row["demand_sha256"] != row["demand_sha256_ref"]:
                    raise ValueError("Unequal paired inputs.")
                result.append(
                    {
                        **{k: row[k] for k in keys},
                        "control": reference,
                        "policy": row["policy"],
                        **{
                            k + "_diff": row[k] - row[k + "_ref"]
                            for k in (
                                "mean_completed_s",
                                "completion_rate",
                                "vehicle_delay_s",
                                "person_delay_s",
                                "weighted_person_delay_s",
                                "scheduled_to_arrival_p95_s",
                                "time_loss_p95_s_completed",
                                "throughput_veh_h",
                                "network_speed_mps",
                                "unfinished",
                                "undeparted",
                                "teleport_starts",
                            )
                        },
                    }
                )
        csv(output / "fixture-paired-deltas.csv", result)
        paired = pd.DataFrame(result)
        if not paired.empty:
            group = paired.groupby(["control", "policy", "profile", "load"])[
                "mean_completed_s_diff"
            ]
            group.agg(["count", "mean", "min", "max"]).to_csv(output / "fixture-paired-by-cell.csv")
    f = pd.DataFrame(forecast)
    if not f.empty:
        keys = ["profile", "load", "seed", "site", "link", "edge", "time_s", "horizon_min"]
        pair = f.loc[f["policy"].eq("forecast-on")].merge(
            f.loc[f["policy"].eq("fixed")], on=keys, suffixes=("_s1", "_s0"), validate="one_to_one"
        )
        for arm in ("s0", "s1"):
            error = pair[f"prediction_speed_mps_{arm}"] - pair[f"target_speed_mps_{arm}"]
            pair[f"error_{arm}"] = error.abs()
        valid = pair[["error_s0", "error_s1"]].notna().all(axis=1)
        grouped = pair.loc[valid].groupby(["profile", "load", "site", "link", "horizon_min"])
        grouped.agg(
            matched=("error_s0", "size"),
            mae_s0_mps=("error_s0", "mean"),
            mae_s1_mps=("error_s1", "mean"),
        ).to_csv(output / "fixture-paired-forecast-accuracy.csv")
        coverage = f.assign(target=f["target_speed_mps"].notna(), bin_s=f["time_s"] // 600 * 600)
        coverage.groupby(
            ["profile", "load", "policy", "site", "link", "horizon_min", "actual_phase", "bin_s"]
        ).agg(
            opportunities=("supported", "size"),
            predicted=("supported", "sum"),
            observed_target=("target", "sum"),
        ).to_csv(output / "fixture-forecast-coverage.csv")
    contrast = [
        r
        for set_ in pair_candidates.values()
        if {"forecast-off", "forecast-on"} <= set_.keys()
        for r in contrast_rows(set_["forecast-off"], set_["forecast-on"])
    ]
    csv(output / "fixture-paired-intervention.csv", contrast)
    write_json(output / "replay-integrity.json", integrity)
