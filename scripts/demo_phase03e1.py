"""Offline Defense Mode CLI for routing queries and recorded experiments."""

import argparse
import json
from pathlib import Path

from scripts.phase03e1_fixture import demand
from scripts.run_phase03e1 import BUNDLE, FIXTURE, PLAN, V2, lines, load_graph, one, verify
from services.routing.engine import Observation, Prediction, Query, RouteEngine
from services.simulation.demand import load_inputs, write_demand


def payload(args, graph, protocol):
    observed = predicted = None
    model = None
    if args.replay_source:
        run = args.replay_source
        verify(run, args.network_dir / "network.net.xml")
        info = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
        if info.get("schema_version") != 3 or info["network_sha256"] != graph.sha:
            raise ValueError("incompatible_replay_source")
        observations = [
            x for x in lines(run / "observation-minutes.jsonl") if x["time_s"] <= args.at
        ]
        if observations:
            item = observations[-1]
            observed = Observation(item["time_s"], graph.sha, item["speeds"])
        if (
            not args.without_forecast
            and graph.version == V2
            and info.get("model_version") == protocol["histgb_registry"]
        ):
            model = protocol["histgb_registry"]
            batch_records = [
                x
                for x in lines(run / "routing-forecasts.jsonl")
                if observed and x["time_s"] == observed.as_of_s and x["horizon_s"] == args.horizon
            ]
            if batch_records:
                item = batch_records[-1]
                predicted = Prediction(
                    item["time_s"],
                    graph.sha,
                    model,
                    "phase03c-histgb-closed-minute",
                    item["horizon_s"],
                    item["edges"],
                )
    return observed, predicted, model


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    q = sub.add_parser("query")
    q.add_argument("work", type=Path)
    q.add_argument("origin")
    q.add_argument("destination")
    q.add_argument("--network", choices=(FIXTURE, V2), default=FIXTURE)
    q.add_argument("--vehicle", default="car")
    q.add_argument("--policy", choices=("R0", "R1", "R2", "R3"), default="R2")
    q.add_argument("--at", type=int, default=0)
    q.add_argument("--preference", choices=("fastest", "reliable", "greenest"), default="fastest")
    q.add_argument("--horizon", type=int, choices=(300, 900), default=300)
    q.add_argument("--without-forecast", action="store_true")
    q.add_argument("--replay-source", type=Path)
    q.add_argument("--output", type=Path)
    replay = sub.add_parser("replay")
    replay.add_argument("run", type=Path)
    replay.add_argument("--compare", type=Path)
    sim = sub.add_parser("sim")
    sim.add_argument(
        "work", type=Path, help="Use a directory with an existing fixture and no manual stage."
    )
    sim.add_argument("--network", choices=(FIXTURE, V2), default=FIXTURE)
    sim.add_argument("--participation", type=float, default=0.75)
    sim.add_argument("--compliance", type=float, default=0.5)
    sim.add_argument("--policy", choices=("R0", "R1", "R2", "R3"), default="R2")
    sim.add_argument("--seed", type=int, default=85101)
    sim.add_argument("--load", type=int, default=48)
    args = parser.parse_args()
    protocol = json.loads(PLAN.read_text(encoding="utf-8"))
    if args.command == "replay":
        for run in (args.run, args.compare):
            if run is None:
                continue
            report = verify(run)
            print(json.dumps({"mode": "REPLAY", **report}))
            if report["status"] == "PASS" and (run / "routing-kpi.json").exists():
                print((run / "routing-kpi.json").read_text(encoding="utf-8"))
        return
    if args.command == "sim":
        if not (
            0 <= args.participation <= 1
            and 0 <= args.compliance <= 1
            and 4 <= args.load <= 500
            and 0 <= args.seed <= 2**31 - 1
        ):
            parser.error("manual simulation parameters outside demo range")
        work = args.work.resolve()
        folder = BUNDLE if args.network == V2 else work / "fixture"
        graph = load_graph(folder, args.network, protocol)
        stage = work / "manual"
        stage.mkdir()
        shared = stage / "registered-demand"
        shared.mkdir()
        if args.network == V2:
            write_demand(
                folder / "network.net.xml", shared, protocol["road_profile"], args.load, args.seed
            )
        else:
            demand(folder, shared, args.load, args.seed)
        run = stage / f"{args.network}-{args.load}-{args.seed}-{args.policy}"
        item = one(
            folder,
            shared,
            run,
            graph,
            protocol,
            {
                "stage": "manual",
                "seed": args.seed,
                "load": args.load,
                "cutoff": protocol["networks"][args.network]["cutoff_s"],
            },
            [args.policy, args.participation, args.compliance],
        )
        print(
            json.dumps(
                {
                    "mode": "LIVE_SIMULATION",
                    "status": item["status"],
                    "run": str(run),
                    "error": item.get("error"),
                }
            )
        )
        if item["status"] != "completed":
            raise SystemExit(1)
        return
    args.network_dir = BUNDLE if args.network == V2 else args.work / "fixture"
    graph = load_graph(args.network_dir, args.network, protocol)
    observed, predicted, model = payload(args, graph, protocol)
    vehicles, _ = load_inputs()
    router = RouteEngine(
        graph, {k: v["maxSpeed"] for k, v in vehicles.items()}, protocol["policy"], model
    )
    result = router.recommend(
        Query(
            "demo-synthetic-od",
            args.origin,
            args.destination,
            args.at,
            args.vehicle,
            args.policy,
            graph.version,
            graph.sha,
            observed.as_of_s if observed else None,
            model,
            ("road",),
            1.8,
            "PROVISIONAL" if args.network == V2 else "SYNTHETIC",
            preference=args.preference,
        ),
        observed,
        predicted,
        horizon=args.horizon,
    )
    result["mode"] = "DEMO_REPLAY_OBSERVATIONS" if observed else "DEMO_FREEFLOW"
    result["data_class"] = "synthetic_demo"
    text = json.dumps(result, indent=2)
    if args.output:
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(text)
    print(text)


if __name__ == "__main__":
    main()
