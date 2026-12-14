"""CLI for synthetic pre-trip queries, manual SUMO and recorded replay."""

import argparse
import json
from pathlib import Path

from scripts.run_phase03e2 import (
    BUNDLE,
    FIXTURE,
    PLAN,
    V2,
    load,
    load_graph,
    one,
    original,
    reference,
    verify,
)
from services.departure.optimizer import DepartureQuery, Optimizer
from services.simulation.demand import load_inputs


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    query = sub.add_parser("query")
    query.add_argument("work", type=Path)
    query.add_argument("route", nargs="+")
    query.add_argument("--depart", type=int, required=True)
    query.add_argument("--as-of", type=int, default=0)
    query.add_argument("--flex", type=int, choices=(0, 10, 15, 30), default=15)
    query.add_argument("--preferred-arrival", type=int)
    query.add_argument("--vehicle", default="car")
    query.add_argument("--mode", choices=("D0", "D1", "D2", "D3", "D4"), default="D3")
    query.add_argument("--decline", action="store_true")
    query.add_argument("--output", type=Path)
    manual = sub.add_parser("live")
    manual.add_argument("work", type=Path)
    manual.add_argument("--load", type=int, default=60)
    manual.add_argument("--seed", type=int, default=86131)
    manual.add_argument("--flex", type=int, choices=(0, 10, 15, 30), default=15)
    manual.add_argument("--participation", type=float, default=0.75)
    manual.add_argument("--compliance", type=float, default=0.5)
    manual.add_argument("--routing", action=argparse.BooleanOptionalAction, default=True)
    manual.add_argument("--departure", action=argparse.BooleanOptionalAction, default=True)
    for parser in (query, manual):
        parser.add_argument("--network", choices=(FIXTURE, V2), default=FIXTURE)
    replay = sub.add_parser("replay")
    replay.add_argument("run", type=Path, nargs="+")
    a = p.parse_args()
    if a.command == "replay":
        for run in a.run:
            v = verify(run)
            print(
                json.dumps(
                    {
                        "mode": "RECORDED REPLAY",
                        "verify": v,
                        "kpi": load(run / "kpi.json")
                        if v["status"] == "PASS" and (run / "kpi.json").exists()
                        else None,
                    }
                )
            )
        return
    plan = load(PLAN)
    work = a.work.resolve()
    folder = BUNDLE if a.network == V2 else work / "fixture"
    graph = load_graph(folder, a.network, plan)
    ref = reference(work / "reference" / a.network / "reference.json", graph, plan)
    if a.command == "query":
        types, _ = load_inputs()
        optimizer = Optimizer(graph, {k: v["maxSpeed"] for k, v in types.items()}, plan, ref)
        result = optimizer.optimize(
            DepartureQuery(
                "demo-query",
                "synthetic-demo",
                a.route[0],
                a.route[-1],
                a.vehicle,
                float(a.depart),
                max(0, a.depart - a.flex * 60),
                a.depart + a.flex * 60,
                a.as_of,
                a.preferred_arrival,
                1.8,
                a.mode,
                not a.decline,
                not a.decline,
                graph.version,
                graph.sha,
                None,
                "PROVISIONAL" if a.network == V2 else "SYNTHETIC",
            ),
            tuple(a.route),
        )
        result.update(
            mode="SYNTHETIC_PRETRIP_QUERY",
            reference_sha256=ref.version,
            keep_original_action={"enabled": True, "departure_s": a.depart},
            accept_action={"enabled": result["status"] == "RECOMMEND"},
            decline_action={"enabled": True},
            data_class="synthetic_demo",
        )
        string = json.dumps(result, indent=2)
        if a.output:
            with a.output.open("x", encoding="utf-8") as f:
                f.write(string)
        print(string)
    else:
        if not (
            4 <= a.load <= 500
            and 0 <= a.seed <= 2**31 - 1
            and 0 <= a.participation <= 1
            and 0 <= a.compliance <= 1
        ):
            p.error("manual parameters outside demo limits")
        manual_root = work / "manual"
        manual_root.mkdir(exist_ok=True)
        name = f"{a.network}-{a.seed}-{a.load}"
        shared = manual_root / f"cohort-{name}"
        original(shared, folder, a.network, plan, a.load, a.seed)
        arms = {(False, False): "D0", (True, False): "D1", (False, True): "D2", (True, True): "D3"}
        arm = arms[a.routing, a.departure]
        run = manual_root / f"{name}-{arm}"
        result = one(
            run,
            folder,
            graph,
            plan,
            shared / "original.rou.xml",
            "manual",
            a.seed,
            a.load,
            arm,
            a.participation,
            a.compliance,
            ref,
            flex_override=a.flex,
        )
        print(
            json.dumps(
                {
                    "mode": "LIVE SIMULATION",
                    "status": result["status"],
                    "run_id": run.name,
                    "location": str(run),
                }
            )
        )
        if result["status"] != "completed":
            raise SystemExit(1)


if __name__ == "__main__":
    main()
