"""Registered S0 routing-only experiment. Evidence is append-only per run."""

import argparse
import json
import shutil
import time
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

import pandas as pd
import psutil

from scripts.phase03e1_fixture import build, demand
from scripts.prepare_network import sha256
from scripts.run_signal_experiment import BUNDLE, DATA, MODELS
from scripts.run_smoke import ROOT, write_json
from services.routing.engine import RouteEngine
from services.routing.eta import evaluate, percent
from services.routing.graph import RouteGraph
from services.routing.traci_adapter import LiveRouter, cohort
from services.signal_control.forecast import ForecastAdapter
from services.signal_control.research_metrics import delay_summary
from services.simulation import engine
from services.simulation.demand import load_inputs, write_demand
from services.simulation.kpi import edge_table, trip_table

PLAN = ROOT / "simulation/configs/phase03e1-routing-pilot.json"
FIXTURE = "route-choice-fixture-v1"
V2 = "van-thanh-v2"


def lines(path):
    with path.open(encoding="utf-8") as source:
        yield from map(json.loads, source)


def load_graph(folder, version, protocol):
    return RouteGraph(
        folder / "network.net.xml",
        folder / "route-guards.json",
        version,
        protocol["v2_network_sha256"] if version == V2 else None,
    )


def load_demand(file):
    root = ET.parse(file).getroot()
    route = {r.attrib["id"]: r.attrib["edges"].split() for r in root.findall("route")}
    return {
        v.attrib["id"]: {
            "path": route[v.attrib["route"]],
            "kind": v.attrib["type"],
            "schedule": float(v.attrib["depart"]),
        }
        for v in root.findall("vehicle")
    }


def source_hashes():
    paths = [
        *sorted((ROOT / "services/routing").glob("*.py")),
        Path(__file__),
        ROOT / "scripts/phase03e1_fixture.py",
        ROOT / "services/simulation/engine.py",
    ]
    return {p.relative_to(ROOT).as_posix(): sha256(p) for p in paths}


def export(run, manifest, controller, routes, events, series):
    history = list(lines(run / "route-events.jsonl"))
    by_vehicle = {}
    for event in history:
        if "vehicle" in event:
            by_vehicle.setdefault(event["vehicle"], []).append(event)
    trip = trip_table(run / "demand.rou.xml", run / "tripinfo.xml", manifest["steps"])
    actual = {
        row.attrib["id"]: float(row.attrib["routeLength"])
        for row in ET.parse(run / "tripinfo.xml").getroot().findall("tripinfo")
    }
    rows = []
    person = []
    for tr in trip.itertuples(index=False):
        records = by_vehicle.get(tr.vehicle_id, ())
        eta = [d for d in records if d["kind"] in ("initial_eta", "update_eta")]
        initial = next((d for d in eta if d["kind"] == "initial_eta"), None)
        latest = eta[-1] if eta else None
        applied = sum(d.get("reason") == "applied" for d in records)
        declined = any(d.get("reason") == "declined" for d in records)
        participate, _ = cohort(
            manifest["seed"], tr.vehicle_id, manifest["participation"], manifest["compliance"]
        )
        label = (
            "accepted"
            if applied
            else "declined"
            if declined
            else "no_offer"
            if participate
            else "not_participating"
        )
        path = routes[tr.vehicle_id]["path"]
        freeflow = sum(controller.router.freeflow(edge, tr.vehicle_type) for edge in path)
        base_distance = sum(controller.router.graph.length[e] for e in path)
        arrive = float(tr.arrival_s) if tr.completed else None
        distance = actual.get(tr.vehicle_id)
        departed = pd.notna(tr.departure_s)
        trip_delay = max(0, tr.system_time_lower_bound_s - freeflow)
        rows.append(
            {
                "vehicle_id": tr.vehicle_id,
                "vehicle_type": tr.vehicle_type,
                "group": label,
                "participated": participate,
                "applied": applied,
                "completed": tr.completed,
                "departed": bool(departed),
                "scheduled_s": tr.schedule_s,
                "bucket_s": int(tr.schedule_s) // 600 * 600,
                "od": f"{path[0]}->{path[-1]}",
                "scheduled_route": " ".join(path),
                "actual_arrival_s": arrive,
                "system_time_lower_bound_s": tr.system_time_lower_bound_s,
                "trip_delay_lower_bound_s": trip_delay,
                "actual_travel_s": tr.duration_s,
                "waiting_s": tr.waiting_s,
                "distance_m": distance if distance is not None and distance >= 0 else None,
                "detour_vs_original_m": distance - base_distance
                if tr.completed and distance is not None and distance >= 0
                else None,
                "eta_issued": initial is not None,
                "eta_error_s": initial["arrival_estimate_s"] - arrive
                if initial and tr.completed
                else None,
                "updated_eta_error_s": latest["arrival_estimate_s"] - arrive
                if latest and latest["kind"] == "update_eta" and tr.completed
                else None,
            }
        )
        person.append(
            {
                "type": tr.vehicle_type,
                "arrival_s": arrive,
                "departed": departed,
                "scheduled_s": tr.schedule_s,
                "free_flow_s": freeflow,
            }
        )
    table = pd.DataFrame(rows)
    table.to_csv(run / "routing-trips.csv", index=False)
    edges = edge_table(run / "edge-metrics.xml")
    edges.to_csv(run / "routing-edges.csv", index=False)
    pd.DataFrame(series).to_csv(run / "routing-network-series.csv", index=False)
    finish = table.loc[table["completed"]]
    class_delay = delay_summary(
        person, manifest["steps"], {"car": 1.5, "motorcycle": 1.1, "bus": 22, "ambulance": 2}, {}
    )
    speed = (edges["speed_mps"] * edges["vehicle_seconds"]).sum() / max(
        1.0, edges["vehicle_seconds"].sum()
    )
    updates = table["updated_eta_error_s"].dropna().tolist()
    return {
        **events,
        **class_delay,
        "eta": evaluate(rows),
        "updated_eta": evaluate(
            [
                {
                    **r,
                    "eta_issued": r["updated_eta_error_s"] is not None,
                    "eta_error_s": r["updated_eta_error_s"],
                }
                for r in rows
            ]
        ),
        "eta_update_count": len(updates),
        "network_speed_mps": float(speed),
        "completion_rate": len(finish) / len(table),
        "throughput_veh_h": len(finish) * 3600 / manifest["steps"],
        "mean_system_time_lower_bound_s": float(table["system_time_lower_bound_s"].mean()),
        "p95_delay_lower_bound_s": float(table["trip_delay_lower_bound_s"].quantile(0.95)),
        "groups": {str(k): int(n) for k, n in table["group"].value_counts().items()},
        "runtime": dict(controller.stats),
        "queries": len(controller.query_ms),
        "query_latency_p95_ms": percent(controller.query_ms, 0.95),
        "inference_latency_p95_ms": percent(controller.forecast_inference_ms, 0.95),
        "inference_calls": controller.forecast.calls if controller.forecast else 0,
        "inference_request_rows": controller.forecast.rows if controller.forecast else 0,
        "forecast_load_issue": controller.forecast.failure
        if controller.forecast
        else "forecast_not_configured",
    }


def one(
    folder, shared, output, graph, protocol, case, arm, *, extra_observed_edges=(), checkpoint=None
):
    output.mkdir(parents=True)
    setup = time.perf_counter()
    manifest = {
        "schema_version": 3,
        "scenario_id": protocol["scenario_id"],
        "run_id": output.name,
        **case,
        "network_version": graph.version,
        "network_sha256": graph.sha,
        "route_guards_sha256": graph.guard_sha,
        "plan_sha256": sha256(PLAN),
        "routing_policy": arm[0],
        "signal_policy": "native-fixed",
        "participation": arm[1],
        "compliance": arm[2],
        "config": protocol["policy"],
        "max_steps": case["cutoff"],
        "data_quality": "PROVISIONAL" if graph.version == V2 else "SYNTHETIC",
        "runtime_sources_sha256": source_hashes(),
        "code": engine.git_state(),
        "steps": 0,
        "status": "failed",
        "resources": {
            "host_available_min_bytes": psutil.virtual_memory().available,
            "sumo_sampled_rss_max_bytes": 0,
        },
    }
    shutil.copy2(shared / "demand.rou.xml", output / "demand.rou.xml")
    manifest["demand_sha256"] = sha256(output / "demand.rou.xml")
    routes = load_demand(output / "demand.rou.xml")
    vehicles, _ = load_inputs()
    target_edges = set(
        e
        for e, _ in Counter(edge for item in routes.values() for edge in item["path"]).most_common(
            32
        )
    )
    target_edges.update(extra_observed_edges)
    manifest["observation_edges"] = sorted(target_edges)
    model = protocol["histgb_registry"] if graph.version == V2 and arm[0] == "R3" else None
    controller = None
    try:
        engine.instrument(folder, output)
        router = RouteEngine(
            graph, {k: v["maxSpeed"] for k, v in vehicles.items()}, protocol["policy"], model
        )
        provider = (
            ForecastAdapter(MODELS, DATA, model, graph.sha, target_edges, protocol["road_profile"])
            if model
            else None
        )
        manifest["model_version"] = model
        controller = LiveRouter(router, protocol["policy"], arm, routes, target_edges, provider)
        series, events = engine.simulate(
            output,
            folder,
            manifest,
            case["cutoff"],
            120,
            25,
            controller,
            checkpoint=checkpoint,
        )
        controller.close()
        kpi = export(output, manifest, controller, routes, events, series)
        write_json(output / "routing-kpi.json", kpi)
        manifest["status"] = "completed"
        if kpi["collision_vehicle_involvements"]:
            manifest["safety_issue"] = "collision_involvement"
    except Exception as exc:
        manifest["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        if controller:
            controller.close()
        manifest["wall_s"] = time.perf_counter() - setup
        manifest["streams"] = {p.name: sha256(p) for p in sorted(output.iterdir()) if p.is_file()}
        manifest["payload_bytes"] = sum(p.stat().st_size for p in output.iterdir())
        write_json(output / "manifest.json", manifest)
    return manifest


def verify(run, fixture=None):
    path = run / "manifest.json"
    info = json.loads(path.read_text(encoding="utf-8"))
    if info.get("schema_version", 1) < 3:
        return {
            "status": "LEGACY_READ_ONLY",
            "schema_version": info.get("schema_version", 1),
            "run_id": info["run_id"],
        }
    if info["schema_version"] != 3:
        raise ValueError("unsupported_replay_version")
    if fixture and sha256(fixture) != info["network_sha256"]:
        raise ValueError("replay_graph_mismatch")
    for name, digest in info["streams"].items():
        p = (run / name).resolve()
        if not p.is_relative_to(run.resolve()) or sha256(p) != digest:
            raise ValueError(f"replay_hash_mismatch:{name}")
    return {
        "status": "PASS",
        "run_id": info["run_id"],
        "run_status": info["status"],
        "streams": len(info["streams"]),
    }


def batch(root, protocol, stage, network_set):
    networks = protocol["networks"]
    bucket = root / stage
    bucket.mkdir(exist_ok=True)
    for name in network_set:
        folder = BUNDLE if name == V2 else root / "fixture"
        graph = load_graph(folder, name, protocol)
        local = bucket / name
        local.mkdir()
        subset = (
            [protocol["development"]]
            if stage == "development"
            else [
                {"load": size, "seed": seed}
                for size in networks[name]["loads"]
                for seed in protocol["independent_seeds"]
            ]
        )
        summaries = []
        status = "PASS"
        for case in subset:
            shared = local / f"demand-{case['load']}-{case['seed']}"
            shared.mkdir()
            if name == V2:
                write_demand(
                    folder / "network.net.xml",
                    shared,
                    protocol["road_profile"],
                    case["load"],
                    case["seed"],
                )
            else:
                demand(folder, shared, case["load"], case["seed"])
            arms = protocol["arms"]
            for policy, p, c in arms:
                tag = (
                    f"{name}-{case['load']}-{case['seed']}-{policy}-p{int(p * 100)}-c{int(c * 100)}"
                )
                out = local / tag
                result = one(
                    folder,
                    shared,
                    out,
                    graph,
                    protocol,
                    {**case, "cutoff": networks[name]["cutoff_s"], "stage": stage},
                    [policy, p, c],
                )
                verify(out, folder / "network.net.xml")
                row = {
                    k: result.get(k)
                    for k in (
                        "run_id",
                        "status",
                        "error",
                        "safety_issue",
                        "wall_s",
                        "demand_sha256",
                    )
                }
                print(json.dumps(row), flush=True)
                summaries.append(row)
                if result["status"] != "completed" or result.get("safety_issue"):
                    status = "FAIL"
                    break
            if status != "PASS":
                break
        write_json(
            local / "stage.json",
            {
                "status": status,
                "runs": summaries,
                "registered_runs": len(subset) * len(protocol["arms"]),
            },
        )
        if status != "PASS":
            raise SystemExit(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("fixture", "development", "independent", "replay"))
    parser.add_argument("root", type=Path)
    parser.add_argument("--network", choices=(V2, FIXTURE, "both"), default="both")
    args = parser.parse_args()
    root = args.root.resolve()
    if args.command == "replay":
        print(json.dumps(verify(root)))
    elif args.command == "fixture":
        build(root / "fixture")
    else:
        protocol = json.loads(PLAN.read_text(encoding="utf-8"))
        required = protocol["networks"].keys() if args.network == "both" else [args.network]
        if args.command == "independent":
            for name in required:
                if (
                    json.loads(
                        (root / "development" / name / "stage.json").read_text(encoding="utf-8")
                    )["status"]
                    != "PASS"
                ):
                    raise ValueError("Development gate failed.")
        batch(root, protocol, args.command, required)


if __name__ == "__main__":
    main()
