"""Independent repeatability and a real socket-closure fault trial."""

import argparse
import json
from pathlib import Path

from scripts.prepare_network import sha256
from scripts.run_phase03e2 import FIXTURE, PLAN, lines, load, load_graph, one, reference, verify
from scripts.run_smoke import write_json
from services.departure.optimizer import DepartureQuery, Optimizer
from services.routing.eta import percent
from services.simulation.demand import load_inputs


def normalize(path):
    return [{k: v for k, v in row.items() if k != "optimization_ms"} for row in lines(path)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    p.add_argument("--output", default="verification")
    args = p.parse_args()
    work = args.work.resolve()
    root = work / args.output
    root.mkdir()
    folder = work / "fixture"
    plan = load(PLAN)
    graph = load_graph(folder, FIXTURE, plan)
    ref = reference(work / "reference" / FIXTURE / "reference.json", graph, plan)
    primary = work / "independent" / FIXTURE
    seed = plan["evaluation_seeds"][0]
    load_count = plan["cases"][FIXTURE]["load"]
    source = primary / f"cohort-{seed}" / "original.rou.xml"
    old = primary / f"{FIXTURE}-independent-{seed}-D3"
    replay = root / "replica"
    current = one(
        replay,
        folder,
        graph,
        plan,
        source,
        "replica",
        seed,
        load_count,
        "D3",
        *plan["arms"]["D3"],
        ref,
    )
    result = verify(replay)
    checks = {
        key: sha256(old / key) == sha256(replay / key)
        for key in (
            "original.rou.xml",
            "demand.rou.xml",
            "events.jsonl",
            "tripinfo.xml",
            "trips.csv",
            "network-series.csv",
            "queues.jsonl",
            "edges.csv",
        )
        if key != "tripinfo.xml"
    }
    checks["decisions_excluding_runtime"] = normalize(
        old / "schedule-decisions.jsonl"
    ) == normalize(replay / "schedule-decisions.jsonl")
    fault = root / "socket-drop"
    broken = one(
        fault,
        folder,
        graph,
        plan,
        source,
        "fault",
        seed,
        load_count,
        "D0",
        0,
        0,
        ref,
        disconnect=True,
    )
    socket_ok = (
        broken["status"] == "failed"
        and broken["steps"] == 60
        and broken.get("signal_stop_reason", "").startswith("connection_failure:")
    )
    fault_status = verify(fault)
    data, _ = load_inputs()
    optimizer = Optimizer(graph, {k: v["maxSpeed"] for k, v in data.items()}, plan, ref)
    queries = []
    work_ms = []
    import time

    for i in range(60):
        start = float(1800 + i * 20)
        q = DepartureQuery(
            str(i),
            str(i),
            "origin",
            "exit",
            "car",
            start,
            start - 900,
            start + 900,
            0,
            None,
            1.8,
            "D3",
            True,
            True,
            graph.version,
            graph.sha,
            None,
            "SYNTHETIC",
        )
        path = ("origin", "short-in", "short-out", "exit")
        begin = time.perf_counter()
        optimizer.validate(q, path)
        queries.append((time.perf_counter() - begin) * 1000)
        begin = time.perf_counter()
        optimizer.optimize(q, path)
        work_ms.append((time.perf_counter() - begin) * 1000)
    write_json(
        root / "microbenchmark.json",
        {
            "queries": len(queries),
            "validation_p95_ms": percent(queries, 0.95),
            "optimization_p95_ms": percent(work_ms, 0.95),
            "scope": "fixture query, fixed parameters, mixed cold/warm cache",
        },
    )
    gate = current["status"] == "completed" and all(checks.values()) and socket_ok
    write_json(
        root / "gate.json",
        {
            "status": "PASS" if gate else "FAIL",
            "replica": result,
            "checks": checks,
            "socket_fail_stop": socket_ok,
            "fault": fault_status,
        },
    )
    print(json.dumps({"gate": gate, "checks": checks, "socket_fail_stop": socket_ok}))
    if not gate:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
