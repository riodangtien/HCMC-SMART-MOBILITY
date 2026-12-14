"""Fresh, seed-matched research routing using the pinned 03C H5/H15 engines."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.prepare_network import sha256
from scripts.run_phase03e1 import PLAN as ROUTING_PLAN
from scripts.run_phase03e1 import load_graph, one, verify
from services.simulation.demand import write_demand
from services.unified.common import PLAN, V2_NETWORK, lines, read, write


def route_science(folder, arm):
    m = read(folder / "manifest.json")
    k = read(folder / "routing-kpi.json")
    table = pd.read_csv(folder / "routing-trips.csv", dtype={"vehicle_id": str})
    rows = list(lines(folder / "route-events.jsonl"))
    forecasts = list(lines(folder / "routing-forecasts.jsonl"))
    obs = {r["time_s"]: r["speeds"] for r in lines(folder / "observation-minutes.jsonl")}
    forecasts_by_time = {r["time_s"]: r["edges"] for r in forecasts}
    updates = [r for r in rows if r["kind"] == "update_eta"]
    candidate = {}
    for row in updates:
        key = (row["vehicle"], row["time_s"], row["current_edge"], row["destination"])
        coverage = sum(item["source"] == "histgb" for item in row["cost_items"])
        if coverage:
            candidate[key] = row
    edge_rows = {}
    horizon = m["config"]["horizon_s"]
    for origin, records in forecasts_by_time.items():
        for edge, item in records.items():
            actual = obs.get(origin + horizon, {}).get(edge)
            if item["supported"] and actual is not None and item["speed_mps"] is not None:
                edge_rows[(origin, edge)] = (float(item["speed_mps"]), float(actual))
    runtime = k["runtime"]
    primary = {
        "run_id": folder.name,
        "arm": arm,
        "seed": m["seed"],
        "profile": "afternoon",
        "steps": m["steps"],
        "n_scheduled": len(table),
        "completed": int(table.completed.sum()),
        "completion_rate": float(table.completed.mean()),
        "mean_scheduled_elapsed_lower_bound_s": float(table.system_time_lower_bound_s.mean()),
        "mean_completed_travel_s": float(table.actual_travel_s.mean())
        if any(table.completed)
        else None,
        "vehicle_delay_lower_bound_s": k["vehicle_delay_s"],
        "person_delay_lower_bound_person_s": k["person_delay_s"],
        "generalized_cost_travel_only_lower_bound_s": float(table.system_time_lower_bound_s.sum()),
        "route_update_queries": len(updates),
        "queries_with_forecast_cost": len(candidate),
        "full_cohort_forecast_cost_trips": len({key[0] for key in candidate}),
        "applied_in_trip_route_changes": runtime.get("reroutes", 0),
        "forecast_supported_edges": runtime.get("forecast_supported_edges", 0),
        "forecast_edge_opportunities": runtime.get("forecast_edge_opportunities", 0),
        "edge_pairs_with_future_observation": len(edge_rows),
        "updated_eta_matches": k["updated_eta"]["matched"],
        "updated_eta_mae_s": k["updated_eta"]["mae_s"],
        "updated_eta_rmse_s": k["updated_eta"]["rmse_s"],
        "updated_eta_bias_s": k["updated_eta"]["bias_s"],
        "network_speed_mps": k["network_speed_mps"],
        "teleport_starts": k["teleport_starts"],
        "collision_involvements": k["collision_vehicle_involvements"],
        "query_latency_p95_ms": k["query_latency_p95_ms"],
        "inference_latency_p95_ms": k["inference_latency_p95_ms"],
        "wall_s": m["wall_s"],
        "rss_bytes": m["resources"]["sumo_sampled_rss_max_bytes"],
    }
    if edge_rows:
        err = np.array([p - y for p, y in edge_rows.values()])
        primary.update(
            edge_mae_mps=float(abs(err).mean()), edge_rmse_mps=float(np.sqrt((err**2).mean()))
        )
    return primary, table, candidate, edge_rows


def pair(known, seed):
    a, b = known["histgb-h5"], known["histgb-h15"]
    same_queries = a[2].keys() & b[2].keys()
    same_edges = a[3].keys() & b[3].keys()
    output = []
    for arm, rec in known.items():
        errors = (
            [
                rec[2][key]["arrival_estimate_s"] - float(arrival.iloc[0])
                for key in sorted(same_queries)
                if key in rec[2]
                and len(arrival := rec[1].loc[rec[1].vehicle_id.eq(key[0]), "actual_arrival_s"])
                == 1
                and pd.notna(arrival.iloc[0])
            ]
            if arm.startswith("histgb")
            else []
        )
        edge_errors = [abs(rec[3][key][0] - rec[3][key][1]) for key in same_edges if key in rec[3]]
        output.append(
            {
                "seed": seed,
                "arm": arm,
                "common_supported_route_queries": len(same_queries),
                "common_supported_edge_origins": len(same_edges),
                "common_updated_eta_pairs": len(errors),
                "common_updated_eta_mae_s": float(np.mean(np.abs(errors))) if errors else None,
                "common_speed_target_mae_mps": float(np.mean(edge_errors)) if edge_errors else None,
                "comparison_scope": (
                    "Same cohort; equal edge origins for speed and vehicle/time/edge/destination "
                    "for ETA; outcomes are arm-specific"
                ),
            }
        )
    return output


def execute(destination, plan):
    destination.mkdir(parents=True)
    setup = plan["h15_routing"]
    template = read(ROUTING_PLAN)
    if (template["histgb_registry"], template["v2_network_sha256"]) != (
        plan["pinned_forecast_registry"],
        plan["van_thanh_sha256"],
    ):
        raise ValueError("INCOMPATIBLE_INHERITED_ROUTING_TEMPLATE")
    graph = load_graph(V2_NETWORK, setup["network"], template)
    all_rows, shared_rows, states = [], [], []
    for seed in setup["seed_set"]:
        shared = destination / f"seed-{seed}"
        shared.mkdir()
        write_demand(V2_NETWORK / "network.net.xml", shared, setup["profile"], setup["load"], seed)
        expected_hash = sha256(shared / "demand.rou.xml")
        known = {}
        for arm, (policy, horizon, participation, compliance) in setup["arms"].items():
            run = shared / arm
            protocol = {
                **template,
                "road_profile": setup["profile"],
                "policy": template["policy"] | {"horizon_s": horizon},
            }
            m = one(
                V2_NETWORK,
                shared,
                run,
                graph,
                protocol,
                {
                    "seed": seed,
                    "load": setup["load"],
                    "cutoff": setup["cutoff_s"],
                    "stage": "phase03g-h15-independent",
                    "h15_arm": arm,
                    "phase03g_protocol_sha256": sha256(PLAN),
                },
                [policy, participation, compliance],
            )
            states.append(
                {
                    "run": run.relative_to(destination).as_posix(),
                    "seed": seed,
                    "status": m["status"],
                    "error": m.get("error"),
                    "manifest_sha256": sha256(run / "manifest.json"),
                }
            )
            write(destination / "progress.json", states)
            if m["status"] != "completed" or m.get("safety_issue"):
                raise RuntimeError(f"ROUTING_PILOT_FAILED:{run.name}:{m.get('error')}")
            assert m["demand_sha256"] == expected_hash and verify(run)["status"] == "PASS"
            data = route_science(run, arm)
            if data[0]["teleport_starts"] or data[0]["collision_involvements"]:
                raise RuntimeError("ROUTING_PILOT_SAFETY_STOP")
            known[arm] = data
            all_rows.append(data[0])
            pd.DataFrame(all_rows).to_csv(destination / "full-cohort.csv", index=False)
            print(json.dumps(data[0], allow_nan=False), flush=True)
        shared_rows.extend(pair(known, seed))
        pd.DataFrame(shared_rows).to_csv(destination / "common-support.csv", index=False)
    write(
        destination / "summary.json",
        {
            "status": "COMPLETE",
            "scope": "PROVISIONAL_SYNTHETIC_TRIPS",
            "runs": len(states),
            "scientific_cutoff_s": setup["cutoff_s"],
            "registered_plan_sha256": sha256(PLAN),
            "arms": list(setup["arms"]),
            "same_seed_cohorts": setup["seed_set"],
            "limitations": (
                "Research cost heuristic; in-trip ETA uncalibrated; "
                "generalized cost includes travel time only."
            ),
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    execute(args.out.resolve(), read(PLAN))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
