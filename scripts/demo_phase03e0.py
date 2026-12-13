"""Local walkthrough of registered runs with verified signal and KPI evidence."""

import argparse
import json
import subprocess
from pathlib import Path

from scripts.audit_phase03e0 import rows
from scripts.run_phase03e0 import SITES, verify
from scripts.run_smoke import sumo_binary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument(
        "--stage",
        choices=("development", "validation", "independent", "faults"),
        default="independent",
    )
    parser.add_argument("--profile", choices=("morning", "afternoon"), default="morning")
    parser.add_argument("--load", type=int, default=500)
    parser.add_argument("--seed", type=int, default=83211)
    parser.add_argument("--policy", default="forecast-on")
    parser.add_argument("--compare", default="fixed")
    parser.add_argument("--at", type=int, default=60)
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Open native fixed-time simulation for geometry inspection.",
    )
    args = parser.parse_args()
    stage = args.work.resolve() / args.stage
    names = tuple(dict.fromkeys((args.policy, args.compare)))
    for name in names:
        run = stage / f"{args.profile}-{args.load}-{args.seed}-{name}"
        manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
        if args.at < 0 or args.at > manifest["steps"]:
            parser.error("--at is outside the recorded trace.")
        output = verify(run)
        output["mode"] = "REPLAY"
        output["network_sha256"] = manifest["network_sha256"]
        output["actual_signals"] = {
            site: next(
                r
                for r in rows(run / "junctions" / site / "signal-timeline.jsonl")
                if r["time_s"] == args.at
            )
            for site in SITES
        }
        output["kpi"] = json.loads((run / "kpi.json").read_text(encoding="utf-8"))
        print(json.dumps(output), flush=True)
    if args.gui:
        if args.stage == "faults" or "fixed" not in names:
            parser.error("--gui requires a verified fixed run.")
        native = stage / f"{args.profile}-{args.load}-{args.seed}-fixed"
        fixture = args.work.resolve() / "fixture/network.net.xml"
        subprocess.run(
            [
                sumo_binary("sumo-gui"),
                "-n",
                str(fixture),
                "-r",
                str(native / "demand.rou.xml"),
                "--seed",
                str(args.seed),
                "--step-length",
                "1",
                "--time-to-teleport",
                "300",
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
