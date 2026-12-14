"""Frozen reference, calibration and paired departure experiments on local SUMO."""

import argparse
import json
import random
import shutil
import time
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd
import psutil

from scripts.phase03e1_fixture import build, demand
from scripts.prepare_network import sha256
from scripts.run_phase03e0 import xml
from scripts.run_phase03e1 import V2, lines, load_graph
from scripts.run_signal_experiment import BUNDLE, plan_load
from scripts.run_smoke import ROOT, write_json
from services.departure.optimizer import Optimizer, Reference, penalties
from services.departure.schedule import adapt, check, peak, schedule
from services.routing.eta import evaluate, percent
from services.signal_control.controller import SignalController
from services.signal_control.research_metrics import delay_summary
from services.simulation import engine
from services.simulation.demand import load_inputs, write_demand
from services.simulation.kpi import edge_table, trip_table

PLAN = ROOT / "simulation/configs/phase03e2-preregister.json"
FIXTURE = "departure-peak-fixture-v1"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def capture_sources():
    files = (
        *sorted((ROOT / "services/departure").glob("*.py")),
        Path(__file__),
        ROOT / "services/routing/graph.py",
        ROOT / "services/routing/engine.py",
        ROOT / "services/simulation/engine.py",
        ROOT / "scripts/phase03e1_fixture.py",
    )
    return {p.relative_to(ROOT).as_posix(): sha256(p) for p in files}


def original(path, folder, network, plan, count, seed, ref=False):
    path.mkdir(parents=True)
    if network == V2:
        write_demand(folder / "network.net.xml", path, plan["profile"], count, seed)
    else:
        demand(folder, path, count, seed)
    root, _, vehicles = schedule(path / "demand.rou.xml")
    rng = random.Random(seed ^ 2695)
    for v in vehicles.values():
        if network == V2:
            t = 1800 + float(v.attrib["depart"])
        else:
            t = rng.uniform(2260, 2650) if rng.random() < 0.72 else rng.uniform(900, 4800)
            if ref and v.attrib["route"] == "short" and rng.random() < 0.18:
                v.attrib["route"] = "long"
        v.attrib["depart"] = f"{t:.2f}"
        root.remove(v)
    root.extend(
        sorted(vehicles.values(), key=lambda v: (float(v.attrib["depart"]), v.attrib["id"]))
    )
    xml(path / "original.rou.xml", root)


class Monitor:
    """Observe queue samples and optionally host the already-audited S1 controller."""

    def __init__(self, edges, controller=None, disconnect=False):
        self.edges = edges
        self.controller = controller
        self.disconnect = disconnect
        self.stream = None
        self.context = None

    def start(self, link, output, manifest):
        self.link = link
        self.manifest = manifest
        self.stream = (output / "queues.jsonl").open("x", encoding="utf-8", newline="\n")
        if self.controller:
            self.context = {**manifest, "signal_output": str(output)}
            self.controller.start(link, output, self.context)

    def step(self, second):
        if self.disconnect and second == 60:
            self.link.close(wait=False)
            self.link.simulation.getDepartedIDList()
        if self.controller:
            self.controller.step(second)
        if second % 60 == 0:
            values = {e: self.link.edge.getLastStepHaltingNumber(e) for e in self.edges}
            self.stream.write(
                json.dumps({"time_s": second, "halts": values}, sort_keys=True) + "\n"
            )

    def connection_lost(self, exc):
        self.manifest["signal_stop_reason"] = f"connection_failure:{type(exc).__name__}"

    def close(self, manifest):
        if self.stream:
            self.stream.close()
        if self.controller and self.context:
            self.controller.close(self.context)
            manifest["signal"] = self.context["signal"]
            if "signal_stop_reason" in self.context:
                manifest["signal_stop_reason"] = self.context["signal_stop_reason"]


def export(run, manifest, records, plan, events, series):
    trips = trip_table(run / "demand.rou.xml", run / "tripinfo.xml", manifest["steps"])
    rows = []
    person = []
    eta = []
    occupancy = plan["occupancy"]
    for trip in trips.itertuples(index=False):
        d = records[trip.vehicle_id]
        arrive = float(trip.arrival_s) if trip.completed else None
        elapsed = float(trip.system_time_lower_bound_s)
        departure = float(trip.departure_s) if pd.notna(trip.departure_s) else None
        at = arrive if arrive is not None else manifest["steps"]
        limits = penalties(
            d["applied_departure_s"],
            d["original_s"],
            at,
            d["preferred_arrival_s"],
            0,
            0,
            plan["weights"],
        )
        # For a censored trip, the earliest possible schedule penalty after cutoff has
        # zero earliness and lateness already accumulated by cutoff.
        elapsed_pen = (
            limits["schedule_penalty_s"]
            if arrive is not None
            else (
                limits["departure_penalty_s"]
                + max(0, at - d["preferred_arrival_s"]) * plan["weights"]["arrival_late"]
                if d["preferred_arrival_s"] is not None
                else limits["departure_penalty_s"]
            )
        )
        estimate = d["pretrip_eta_s"]
        base_distance = d["baseline"]["distance_m"]
        distance = d["proposed"]["distance_m"] if d["status"] == "accepted" else base_distance
        row = {
            k: d[k]
            for k in (
                "trip_id",
                "kind",
                "origin",
                "destination",
                "status",
                "flex_minutes",
                "original_s",
                "participant",
                "offered",
                "compliance_draw",
                "preferred_arrival_s",
                "applied_departure_s",
                "forecast_edges",
                "fallback_edges",
                "edge_opportunities",
            )
        }
        shift = d["applied_departure_s"] - d["original_s"]
        fixed_label = (
            ("fixed_school" if int.from_bytes(d["trip_id"].encode(), "big") % 2 else "fixed_work")
            if not d["flex_minutes"]
            else "flexible"
        )
        row.update(
            {
                "completed": bool(trip.completed),
                "departed": departure is not None,
                "arrival_s": arrive,
                "departed_s": departure,
                "pretrip_eta_s": estimate,
                "query_as_of_s": d["query"]["as_of_s"],
                "eta_error_s": estimate - arrive if arrive is not None else None,
                "eta_issued": True,
                "schedule_shift_s": shift,
                "schedule_penalty_lower_bound_s": elapsed_pen,
                "arrival_late_lower_bound_s": limits["arrival_late_s"],
                "actual_travel_s": trip.duration_s,
                "actual_wait_s": trip.waiting_s,
                "adjusted_system_time_lower_bound_s": elapsed,
                "original_clock_arrival_lower_bound_s": at - d["original_s"],
                "person_delay_lower_bound_s": max(0, elapsed - d["freeflow_original_s"])
                * occupancy[d["kind"]],
                "generalized_lower_bound_s": elapsed
                + elapsed_pen
                + max(0, distance - base_distance) * plan["weights"]["detour_s_per_m"],
                "route_changed": d["original_route"] != d["applied_route"],
                "day_group": fixed_label,
                "route_key": " ".join(d["applied_route"]),
                "query_horizon_bucket_s": int(d["applied_departure_s"] - d["query"]["as_of_s"])
                // 900
                * 900,
            }
        )
        rows.append(row)
        eta.append({k: row[k] for k in ("eta_error_s", "eta_issued", "completed")})
        person.append(
            {
                "type": d["kind"],
                "arrival_s": arrive,
                "departed": departure is not None,
                "scheduled_s": d["applied_departure_s"],
                "free_flow_s": d["freeflow_original_s"],
            }
        )
    frame = pd.DataFrame(rows)
    frame.to_csv(run / "trips.csv", index=False)
    edge = edge_table(run / "edge-metrics.xml")
    edge.to_csv(run / "edges.csv", index=False)
    pd.DataFrame(series).to_csv(run / "network-series.csv", index=False)
    counts = Counter(d["status"] for d in records.values())
    departure_before = peak(frame["original_s"], plan["reference"]["bin_s"])
    departure_after = peak(frame["applied_departure_s"], plan["reference"]["bin_s"])
    samples = list(lines(run / "queues.jsonl"))
    queue = [sum(v["halts"].values()) for v in samples]
    actual = frame["actual_travel_s"].dropna().tolist()
    n = len(frame)
    return {
        **events,
        "trips": n,
        "completed": int(frame["completed"].sum()),
        "completion_rate": float(frame["completed"].mean()),
        "undeparted": int((~frame["departed"]).sum()),
        "incomplete_after_departure": int((frame["departed"] & ~frame["completed"]).sum()),
        "mean_actual_travel_s": sum(actual) / len(actual) if actual else None,
        "median_actual_travel_s": percent(actual, 0.50),
        "p95_actual_travel_s": percent(actual, 0.95),
        "mean_wait_s_departed": float(frame["actual_wait_s"].mean())
        if frame["actual_wait_s"].count()
        else None,
        "system_time_lower_bound_s": float(frame["adjusted_system_time_lower_bound_s"].mean()),
        "original_clock_arrival_lower_bound_s": float(
            frame["original_clock_arrival_lower_bound_s"].mean()
        ),
        "generalized_lower_bound_s": float(frame["generalized_lower_bound_s"].mean()),
        "mean_schedule_penalty_lower_bound_s": float(
            frame["schedule_penalty_lower_bound_s"].mean()
        ),
        "mean_lateness_lower_bound_s": float(frame["arrival_late_lower_bound_s"].mean())
        if frame["arrival_late_lower_bound_s"].count()
        else None,
        "person_delay_lower_bound_s": delay_summary(person, manifest["steps"], occupancy, {})[
            "person_delay_s"
        ],
        "network_speed_mps": float(
            (edge["speed_mps"] * edge["vehicle_seconds"]).sum()
            / max(1, edge["vehicle_seconds"].sum())
        ),
        "throughput_veh_h": len(actual) * 3600 / manifest["steps"],
        "peak_queue_sampled_veh": max(queue, default=0),
        "sampled_queue_edges": len(samples[0]["halts"]) if samples else 0,
        "before": departure_before,
        "after": departure_after,
        "eta": evaluate(eta),
        "choice_counts": dict(counts),
        "participating_trips": int(frame["participant"].sum()),
        "offered_trips": int(frame["offered"].sum()),
        "shifted_trips": int(frame["schedule_shift_s"].ne(0).sum()),
        "route_changed_trips": int(frame["route_changed"].sum()),
        "shift_p95_abs_s": float(frame["schedule_shift_s"].abs().quantile(0.95)),
        "max_optimization_ms": max(d["optimization_ms"] for d in records.values()),
        "p95_optimization_ms": percent([d["optimization_ms"] for d in records.values()], 0.95),
        "mean_candidates": sum(d["candidate_count"] for d in records.values()) / n,
        "forecast_edges": int(frame["forecast_edges"].sum()),
        "fallback_edges": int(frame["fallback_edges"].sum()),
        "evaluated_route_edges": int(frame["edge_opportunities"].sum()),
        "model_inference_calls": 0,
    }


def one(
    path,
    folder,
    graph,
    plan,
    source,
    stage,
    seed,
    load_count,
    arm,
    p,
    c,
    reference=None,
    *,
    signal=False,
    disconnect=False,
    flex_override=None,
    fixture_signal=None,
    checkpoint=None,
):
    path.mkdir(parents=True)
    begin = time.perf_counter()
    manifest = {
        "schema_version": 4,
        "run_id": path.name,
        "scenario_id": (
            "S2-DEPARTURE-S1-FIXTURE"
            if fixture_signal
            else "S2-DEPARTURE-S1-SINGLE"
            if signal
            else plan["scenario"]
        ),
        "stage": stage,
        "seed": seed,
        "load": load_count,
        "arm": arm,
        "participation": p,
        "compliance": c,
        "network_version": graph.version,
        "network_sha256": graph.sha,
        "route_guards_sha256": graph.guard_sha,
        "data_quality": "PROVISIONAL" if graph.version == V2 else "SYNTHETIC",
        "prediction_registry": None,
        "signal_policy": "fixture-pressure"
        if fixture_signal
        else "single-site-pressure"
        if signal
        else "native-fixed",
        "cutoff_s": plan["cases"][graph.version]["cutoff_s"],
        "flex_override_minutes": flex_override,
        "plan": plan,
        "plan_sha256": sha256(PLAN),
        "reference_version": reference.version if reference else None,
        "reference_sources": list(reference.source_ids) if reference else [],
        "runtime_sources_sha256": capture_sources(),
        "signal_bundle": str(folder),
        "steps": 0,
        "resources": {
            "host_available_min_bytes": psutil.virtual_memory().available,
            "sumo_sampled_rss_max_bytes": 0,
        },
        "status": "failed",
    }
    monitor = None
    try:
        before = path / "original.rou.xml"
        after = path / "demand.rou.xml"
        shutil.copy2(source, before)
        vtypes, _ = load_inputs()
        planner = Optimizer(graph, {k: v["maxSpeed"] for k, v in vtypes.items()}, plan, reference)
        records = adapt(
            before,
            after,
            path / "schedule-decisions.jsonl",
            planner,
            plan,
            arm,
            p,
            c,
            seed,
            flex_override=flex_override,
        )
        manifest["input_sha256"] = {f.name: sha256(f) for f in (before, after)}
        manifest["cohort_audit"] = check(before, after, graph, records, arm)
        manifest["digest_scope"] = "unchanged identity and OD; explicit route/departure transform"
        latest = max(d["latest_s"] for d in records.values())
        if manifest["cutoff_s"] < latest + 900:
            raise ValueError("insufficient_clearing_window")
        manifest["latest_allowed_s"] = latest
        manifest["clearing_budget_after_latest_s"] = manifest["cutoff_s"] - latest
        _, _, cars = schedule(before)
        if len(cars) != load_count:
            raise ValueError("unexpected_trip_count")
        focus = tuple(
            e
            for e, _ in Counter(
                e for d in records.values() for e in d["original_route"]
            ).most_common(18)
        )
        if graph.version == FIXTURE:
            focus = tuple(sorted(graph.edges))
        manifest["queue_observation_edges"] = focus
        signal_control = None
        if signal:
            legacy, site, _ = plan_load(folder)
            if site["id"] != plan["s1_single_site"]["site"]:
                raise ValueError("single_site_identity")
            signal_control = SignalController(site, legacy, plan["s1_single_site"]["policy"])
        if fixture_signal:
            signal_control = SignalController(*fixture_signal)
        monitor = Monitor(focus, signal_control, disconnect)
        engine.instrument(folder, path)
        sim_start = time.perf_counter()
        network_series, events = engine.simulate(
            path,
            folder,
            manifest,
            manifest["cutoff_s"],
            120,
            24,
            monitor,
            checkpoint=checkpoint,
        )
        manifest["simulation_wall_s"] = time.perf_counter() - sim_start
        kpi = export(path, manifest, records, plan, events, network_series)
        write_json(path / "kpi.json", kpi)
        manifest["status"] = "completed"
    except Exception as exc:
        manifest["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        if monitor:
            monitor.close(manifest)
        manifest["wall_s"] = time.perf_counter() - begin
        manifest["streams"] = {p.name: sha256(p) for p in sorted(path.iterdir()) if p.is_file()}
        manifest["payload_bytes"] = sum(p.stat().st_size for p in path.iterdir())
        write_json(path / "manifest.json", manifest)
    print(
        json.dumps({k: manifest.get(k) for k in ("run_id", "status", "error", "steps", "wall_s")}),
        flush=True,
    )
    return manifest


def verify(path):
    m = load(path / "manifest.json")
    if m.get("schema_version", 1) < 4:
        return {
            "status": "LEGACY_READ_ONLY",
            "run_id": m["run_id"],
            "schema_version": m.get("schema_version", 1),
        }
    if m["schema_version"] != 4:
        raise ValueError("unsupported_replay_version")
    for name, digest in m["streams"].items():
        p = (path / name).resolve()
        if not p.is_relative_to(path.resolve()) or not p.is_file() or sha256(p) != digest:
            raise ValueError(f"replay_hash_mismatch:{name}")
    if (
        m["status"] == "completed"
        and not {
            "original.rou.xml",
            "demand.rou.xml",
            "trips.csv",
            "kpi.json",
            "queues.jsonl",
            "schedule-decisions.jsonl",
        }
        <= m["streams"].keys()
    ):
        raise ValueError("missing_scientific_streams")
    return {
        "status": "PASS",
        "run_status": m["status"],
        "run_id": m["run_id"],
        "streams": len(m["streams"]),
    }


def freeze_ref(network, graph, paths, plan, output):
    values = defaultdict(lambda: defaultdict(list))
    sources = []
    for path in paths:
        path = path.resolve()
        verify(path)
        m = load(path / "manifest.json")
        if (
            m["stage"] != "reference"
            or m["seed"] not in plan["reference_seeds"]
            or m["network_sha256"] != graph.sha
        ):
            raise ValueError("reference_lineage_mismatch")
        sources.append(
            {"run_id": m["run_id"], "seed": m["seed"], "edge_sha256": sha256(path / "edges.csv")}
        )
        for row in pd.read_csv(path / "edges.csv").itertuples(index=False):
            if pd.notna(row.speed_mps) and row.speed_mps >= 0 and row.vehicle_seconds > 0:
                width = plan["reference"]["bin_s"]
                values[str(int(row.begin_s) // width * width)][row.edge_id].append(
                    (row.speed_mps, row.vehicle_seconds)
                )
    if sorted(x["seed"] for x in sources) != sorted(plan["reference_seeds"]):
        raise ValueError("reference_seed_coverage")
    speeds = {}
    for t, bins in values.items():
        row = {}
        for edge, samples in bins.items():
            weight = sum(n for _, n in samples)
            if weight >= plan["reference"]["minimum_vehicle_seconds"]:
                row[edge] = sum(speed * n for speed, n in samples) / weight
        speeds[t] = row
    write_json(
        output,
        {
            "graph_sha256": graph.sha,
            "network": network,
            "sources": sources,
            "bin_s": width,
            "data_class": "historical_simulated_reference",
            "method": "causal frozen other runs",
            "speeds": speeds,
        },
    )


def reference(path, graph, plan):
    x = load(path)
    if x["graph_sha256"] != graph.sha or {r["seed"] for r in x["sources"]} != set(
        plan["reference_seeds"]
    ):
        raise ValueError("reference_identity_mismatch")
    return Reference(
        graph.sha, sha256(path), x["bin_s"], tuple(r["run_id"] for r in x["sources"]), x["speeds"]
    )


def gate(path, m):
    if m["status"] != "completed":
        return False
    k = load(path / "kpi.json")
    return not k["collision_vehicle_involvements"] and not m.get("signal", {}).get(
        "safety_violations", 0
    )


def run_stage(work, stage, plan):
    parent = work / stage
    parent.mkdir()
    settings = {
        "development": ([plan["development_seed"]], list(plan["arms"])),
        "reference": (plan["reference_seeds"], ["D0"]),
        "validation": (plan["validation_seeds"], ["D0"]),
        "independent": (plan["evaluation_seeds"], list(plan["arms"])),
        "s1-single": ([plan["s1_single_site"]["seed"]], plan["s1_single_site"]["arms"]),
        "sensitivity": ([plan["sensitivity"]["seed"]], [plan["sensitivity"]["arm"]]),
    }
    seeds, arms = settings[stage]
    for network, case in plan["cases"].items():
        if stage == "s1-single" and network != V2 or stage == "sensitivity" and network != FIXTURE:
            continue
        if stage == "independent":
            for prerequisite in ("development", "reference", "validation"):
                if load(work / prerequisite / network / "stage.json")["status"] != "PASS":
                    raise ValueError("required_stage_gate_failed")
        folder = BUNDLE if network == V2 else work / "fixture"
        graph = load_graph(folder, network, plan)
        ref = (
            reference(work / "reference" / network / "reference.json", graph, plan)
            if stage not in ("reference", "development")
            else None
        )
        root = parent / network
        root.mkdir()
        records = []
        ref_paths = []
        count = (
            plan["development_load"]
            if stage == "development"
            else case["reference_load"]
            if stage == "reference"
            else case["load"]
        )
        for seed in seeds:
            cohort = (
                work / "independent" / network / f"cohort-{seed}"
                if stage in ("s1-single", "sensitivity")
                else root / f"cohort-{seed}"
            )
            if stage not in ("s1-single", "sensitivity"):
                original(cohort, folder, network, plan, count, seed, stage == "reference")
            for arm in arms:
                p, c = plan["arms"][arm]
                if stage == "sensitivity":
                    p, c = plan["sensitivity"]["participation"], plan["sensitivity"]["compliance"]
                path = root / f"{network}-{stage}-{seed}-{arm}"
                m = one(
                    path,
                    folder,
                    graph,
                    plan,
                    cohort / "original.rou.xml",
                    stage,
                    seed,
                    count,
                    arm,
                    p,
                    c,
                    ref,
                    signal=stage == "s1-single",
                )
                records.append(verify(path))
                if not gate(path, m):
                    write_json(
                        root / "stage.json",
                        {"status": "FAIL", "runs": records, "failed_run": m["run_id"]},
                    )
                    raise SystemExit(1)
                if stage == "reference":
                    ref_paths.append(path)
        if ref_paths:
            freeze_ref(network, graph, ref_paths, plan, root / "reference.json")
        write_json(
            root / "stage.json",
            {"status": "PASS", "registered_runs": len(seeds) * len(arms), "runs": records},
        )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "stage",
        choices=(
            "fixture",
            "development",
            "reference",
            "validation",
            "independent",
            "s1-single",
            "sensitivity",
            "replay",
        ),
    )
    p.add_argument("work", type=Path)
    args = p.parse_args()
    work = args.work.resolve()
    if args.stage == "fixture":
        build(work / "fixture")
    elif args.stage == "replay":
        print(json.dumps(verify(work)))
    else:
        plan = load(PLAN)
        run_stage(work, args.stage, plan)


if __name__ == "__main__":
    main()
