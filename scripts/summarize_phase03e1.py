"""Paired routing results, coverage, class effects, and compact figures."""

import argparse
import json
from pathlib import Path

import matplotlib
import pandas as pd

from scripts.run_phase03e1 import FIXTURE, V2, lines, verify

matplotlib.use("Agg")
from matplotlib import pyplot as plt  # noqa: E402

from services.routing.eta import evaluate


def data(path):
    return json.loads(path.read_text(encoding="utf-8"))


def records(frame):
    records = frame.to_dict("records")
    for row in records:
        for key, val in row.items():
            if pd.isna(val):
                row[key] = None
    return records


def group_eta(table, columns):
    for keys, group in table.groupby(columns, dropna=False):
        rows = records(group[["completed", "eta_issued", "eta_error_s"]])
        yield {**dict(zip(columns, keys, strict=True)), **evaluate(rows)}


def summarize(work, out):
    out.mkdir(parents=True, exist_ok=True)
    runs, fairness, eta, delivery, edge_load, lane_queues, verified = [], [], [], [], [], [], []
    members = {}
    for stage in ("development", "independent"):
        for p in sorted((work / stage).glob("*/*/manifest.json")):
            info = data(p)
            run = p.parent
            verified.append(verify(run))
            if info["status"] != "completed":
                continue
            k = data(run / "routing-kpi.json")
            m = {
                key: info[key]
                for key in (
                    "stage",
                    "network_version",
                    "load",
                    "seed",
                    "routing_policy",
                    "participation",
                    "compliance",
                    "run_id",
                    "demand_sha256",
                )
            }
            match = (
                m["routing_policy"]
                + f"-p{int(m['participation'] * 100)}-c{int(m['compliance'] * 100)}"
            )
            m["arm"] = match
            trip = pd.read_csv(run / "routing-trips.csv")
            edge = pd.read_csv(run / "routing-edges.csv")
            tlen = trip.loc[trip["completed"], "distance_m"]
            r = k["runtime"]
            total = sum(val for key, val in r.items() if key.startswith("proposed_edges_R3_"))
            used = r.get("proposed_edges_R3_histgb", 0)
            runs.append(
                {
                    **m,
                    **{
                        key: k.get(key)
                        for key in (
                            "completion_rate",
                            "throughput_veh_h",
                            "network_speed_mps",
                            "mean_completed_s",
                            "mean_system_time_lower_bound_s",
                            "p95_delay_lower_bound_s",
                            "vehicle_delay_s",
                            "person_delay_s",
                            "teleport_starts",
                            "collision_vehicle_involvements",
                            "queries",
                            "query_latency_p95_ms",
                            "inference_latency_p95_ms",
                            "inference_calls",
                            "inference_request_rows",
                            "forecast_load_issue",
                        )
                    },
                    "reroutes": r.get("reroutes", 0),
                    "offers": r.get("offers", 0),
                    "means_actual_travel_s": trip.loc[trip["completed"], "actual_travel_s"].mean(),
                    "mean_wait_s_departed": trip["waiting_s"].mean(),
                    "distance_total_completed_m": tlen.sum(),
                    "mean_detour_m_completed": trip["detour_vs_original_m"].mean(),
                    "forecast_cost_edge_uses": used,
                    "forecast_cost_edge_opportunities": total,
                    "forecast_cost_fallback_fraction": 1 - used / total if total else None,
                    "forecast_supported_edges": r.get("forecast_supported_edges", 0),
                    "forecast_edge_opportunities": r.get("forecast_edge_opportunities", 0),
                    "wall_s": info["wall_s"],
                    "steps": info["steps"],
                    "payload_bytes": info["payload_bytes"],
                    **info["resources"],
                }
            )
            for (group, kind), t in trip.groupby(["group", "vehicle_type"]):
                factor = {"car": 1.5, "motorcycle": 1.1, "bus": 22, "ambulance": 2}[kind]
                fairness.append(
                    {
                        **m,
                        "group": group,
                        "vehicle_type": kind,
                        "scheduled": len(t),
                        "completed": int(t["completed"].sum()),
                        "participated": int(t["participated"].sum()),
                        "reroutes": int(t["applied"].sum()),
                        "mean_system_time_lower_bound_s": t["system_time_lower_bound_s"].mean(),
                        "person_delay_lower_bound_s": t["trip_delay_lower_bound_s"].sum() * factor,
                        "p95_delay_lower_bound_s": t["trip_delay_lower_bound_s"].quantile(0.95),
                        "mean_detour_m_completed": t["detour_vs_original_m"].mean(),
                    }
                )
            eta.append({**m, "slice": "network", "eta_kind": "initial", **k["eta"]})

            updated_ids = {
                row["vehicle"]
                for row in lines(run / "route-events.jsonl")
                if row["kind"] == "update_eta"
            }
            for kind in ("initial", "updated"):
                e = trip.copy()
                if kind == "updated":
                    e["eta_error_s"] = e["updated_eta_error_s"]
                    e["eta_issued"] = e["vehicle_id"].isin(updated_ids)
                if kind == "updated":
                    eta.append(
                        {
                            **m,
                            "slice": "network",
                            "eta_kind": kind,
                            **evaluate(records(e[["completed", "eta_issued", "eta_error_s"]])),
                        }
                    )
                for columns in (["vehicle_type", "bucket_s"], ["od", "vehicle_type"]):
                    eta.extend(
                        {**m, **row, "slice": "+".join(columns), "eta_kind": kind}
                        for row in group_eta(e, columns)
                    )
            for name, rec in k["runtime"].items():
                if name.startswith("reason_"):
                    delivery.append({**m, "status": name.removeprefix("reason_"), "count": rec})
            for edge_id, chunk in edge.groupby("edge_id"):
                edge_load.append(
                    {
                        **m,
                        "edge_id": edge_id,
                        "entered": chunk["entered_veh"].sum(),
                        "waiting_vehicle_s": chunk["waiting_vehicle_s"].sum(min_count=1),
                        "vehicle_seconds": chunk["vehicle_seconds"].sum(),
                    }
                )
            raw = run / "observation-minutes.jsonl"
            with raw.open(encoding="utf-8") as file:
                for line in file:
                    obs = json.loads(line)
                    for e, n in obs.get("halted_at_close", {}).items():
                        lane_queues.append(
                            {**m, "time_s": obs["time_s"], "edge_id": e, "halted": n}
                        )
            if stage == "independent":
                members[(m["network_version"], m["load"], m["seed"], match)] = trip
    run_table = pd.DataFrame(runs)
    pair = []
    shifts = []
    user_effects = []
    fields = (
        "mean_system_time_lower_bound_s",
        "mean_completed_s",
        "completion_rate",
        "person_delay_s",
        "throughput_veh_h",
        "p95_delay_lower_bound_s",
        "mean_detour_m_completed",
    )
    arms = (
        ("R1-p0-c0", "R0-p0-c0"),
        ("R2-p75-c50", "R1-p0-c0"),
        ("R3-p75-c50", "R2-p75-c50"),
        ("R2-p100-c100", "R2-p75-c50"),
    )
    by_edge = pd.DataFrame(edge_load)
    for contrast, ref in arms:
        keys = ["network_version", "load", "seed"]
        primary = run_table.loc[run_table["stage"].eq("independent")]
        comp = primary.loc[primary["arm"].eq(contrast)].merge(
            primary.loc[primary["arm"].eq(ref)],
            on=keys,
            suffixes=("_new", "_ref"),
            validate="one_to_one",
        )
        for row in comp.to_dict("records"):
            if row["demand_sha256_new"] != row["demand_sha256_ref"]:
                raise ValueError("paired demand hashes differ")
            scope = {k: row[k] for k in keys}
            tag = (scope["network_version"], scope["load"], scope["seed"])
            pair.append(
                {
                    **scope,
                    "candidate": contrast,
                    "reference": ref,
                    **{k + "_delta": row[k + "_new"] - row[k + "_ref"] for k in fields},
                }
            )
            aa, bb = members[(*tag, contrast)], members[(*tag, ref)]
            id_keys = ["vehicle_id", "vehicle_type", "scheduled_s", "od"]
            shared = aa.merge(bb, on=id_keys, suffixes=("_new", "_ref"), validate="one_to_one")
            if len(shared) != len(aa) or len(aa) != len(bb):
                raise ValueError("different paired OD schedule")
            shared["system_delta"] = (
                shared["system_time_lower_bound_s_new"] - shared["system_time_lower_bound_s_ref"]
            )
            for (group, kind), item in shared.groupby(["group_new", "vehicle_type"]):
                user_effects.append(
                    {
                        **scope,
                        "candidate": contrast,
                        "reference": ref,
                        "group_candidate": group,
                        "vehicle_type": kind,
                        "matched": len(item),
                        "mean_delta_lower_bound_s": item["system_delta"].mean(),
                        "slower": int(item["system_delta"].gt(0).sum()),
                        "faster": int(item["system_delta"].lt(0).sum()),
                    }
                )
            subset = by_edge.loc[
                by_edge["seed"].eq(tag[2])
                & by_edge["load"].eq(tag[1])
                & by_edge["network_version"].eq(tag[0])
            ]
            a = subset.loc[subset["arm"].eq(contrast)].set_index("edge_id")
            b = subset.loc[subset["arm"].eq(ref)].set_index("edge_id")
            delta = a[["entered", "waiting_vehicle_s", "vehicle_seconds"]].subtract(
                b[["entered", "waiting_vehicle_s", "vehicle_seconds"]], fill_value=0
            )
            for edge_id, change in delta.iterrows():
                shifts.append(
                    {
                        **scope,
                        "candidate": contrast,
                        "reference": ref,
                        "edge_id": edge_id,
                        **change.to_dict(),
                    }
                )
    tables = {
        "run-kpis": run_table,
        "fairness": pd.DataFrame(fairness),
        "eta": pd.DataFrame(eta),
        "decision-reasons": pd.DataFrame(delivery),
        "edge-load": by_edge,
        "sampled-queues": pd.DataFrame(lane_queues),
        "paired-deltas": pd.DataFrame(pair),
        "paired-groups": pd.DataFrame(user_effects),
        "paired-edge-shifts": pd.DataFrame(shifts),
    }
    for name, table in tables.items():
        table.to_csv(out / (name + ".csv"), index=False)
    (out / "replay-integrity.json").write_text(json.dumps(verified, indent=2), encoding="utf-8")
    if pair:
        figure(tables["paired-deltas"], out)


def figure(paired, out):
    labels = {
        "R1-p0-c0": "R1 − R0",
        "R2-p75-c50": "R2 (75%, 50%) − R1",
        "R3-p75-c50": "R3 − R2",
        "R2-p100-c100": "R2 (100%, 100%) − R2 (75%, 50%)",
    }
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), layout="constrained", sharey=True)
    k = "mean_system_time_lower_bound_s_delta"
    for ax, model in zip(axes, (FIXTURE, V2), strict=True):
        local = paired.loc[paired["network_version"].eq(model)]
        for i, (candidate, label) in enumerate(labels.items()):
            y = local.loc[local["candidate"].eq(candidate), k]
            if len(y):
                ax.scatter(y, [i] * len(y), label=label, alpha=0.7)
        ax.set_yticks(range(len(labels)), list(labels.values()))
        ax.axvline(0, color="#657786", linestyle="--", linewidth=1)
        ax.set_title(model)
        ax.set_xlabel("Δ cutoff-limited time / scheduled trip (s)")
        ax.grid(axis="x", alpha=0.2)
    fig.savefig(out / "routing-paired-effects.png", dpi=160)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("work", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    summarize(args.work, args.output)


if __name__ == "__main__":
    main()
