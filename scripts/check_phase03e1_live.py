"""Real SUMO socket loss and repeatability checks, in separate evidence directories."""

import argparse
import json
import shutil
from pathlib import Path

import psutil

from scripts.prepare_network import sha256
from scripts.run_phase03e1 import FIXTURE, PLAN, load_demand, load_graph, one, verify
from scripts.run_smoke import write_json
from services.routing.engine import RouteEngine
from services.routing.traci_adapter import LiveRouter
from services.simulation import engine
from services.simulation.demand import load_inputs


class SocketLoss(LiveRouter):
    def step(self, second):
        if second == 60:
            self.link.close(wait=False)
        super().step(second)


def disconnect(root, folder, graph, protocol, shared):
    run = root / "disconnect"
    run.mkdir()
    shutil.copy2(shared / "demand.rou.xml", run / "demand.rou.xml")
    demand = load_demand(run / "demand.rou.xml")
    settings, _ = load_inputs()
    router = RouteEngine(
        graph, {key: info["maxSpeed"] for key, info in settings.items()}, protocol["policy"]
    )
    router_control = SocketLoss(router, protocol["policy"], ["R2", 0, 0], demand, ["origin"])
    record = {
        "run_id": "routing-traci-disconnect",
        "seed": 85111,
        "schema_version": 3,
        "steps": 0,
        "status": "failed",
        "fault": "close_live_socket_at_60",
        "data_quality": "SYNTHETIC",
        "network_sha256": graph.sha,
        "resources": {
            "host_available_min_bytes": psutil.virtual_memory().available,
            "sumo_sampled_rss_max_bytes": 0,
        },
    }
    try:
        engine.instrument(folder, run)
        engine.simulate(run, folder, record, 180, 20, 15, router_control)
    except Exception as exc:
        record["error"] = type(exc).__name__
    else:
        record["status"] = "unexpected_completion"
    finally:
        router_control.close()
    record["assertion_pass"] = record["steps"] == 60 and record.get(
        "signal_stop_reason", ""
    ).startswith("routing_connection_failure:")
    record["streams"] = {p.name: sha256(p) for p in run.iterdir() if p.is_file()}
    write_json(run / "manifest.json", record)
    verify(run, folder / "network.net.xml")
    return record["assertion_pass"]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    p.add_argument("--subdirectory", default="verification")
    args = p.parse_args()
    work = args.work.resolve()
    folder = work / "fixture"
    protocol = json.loads(PLAN.read_text(encoding="utf-8"))
    graph = load_graph(folder, FIXTURE, protocol)
    raw = work / "independent" / FIXTURE
    reference = raw / f"{FIXTURE}-160-85111-R2-p75-c50"
    shared = raw / "demand-160-85111"
    checks = work / args.subdirectory
    checks.mkdir()
    test = checks / "replica" / reference.name
    result = one(
        folder,
        shared,
        test,
        graph,
        protocol,
        {"load": 160, "seed": 85111, "cutoff": 1100, "stage": "replica"},
        ["R2", 0.75, 0.5],
    )
    manifest = verify(test, folder / "network.net.xml")
    matches = {
        filename: sha256(test / filename) == sha256(reference / filename)
        for filename in (
            "demand.rou.xml",
            "route-events.jsonl",
            "observation-minutes.jsonl",
            "routing-trips.csv",
            "routing-network-series.csv",
            "routing-edges.csv",
        )
    }
    failure_pass = disconnect(checks, folder, graph, protocol, shared)
    passed = result["status"] == "completed" and all(matches.values()) and failure_pass
    write_json(
        checks / "gate.json",
        {
            "status": "PASS" if passed else "FAIL",
            "replay": manifest,
            "match": matches,
            "disconnect": failure_pass,
        },
    )
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
