"""Read the paired Phase 03D seed 7104 without replaying or modifying historical outputs."""

import argparse
import json
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

import pandas as pd

from scripts.audit_phase03e0 import EVAL, D, rows
from scripts.prepare_network import sha256
from scripts.run_smoke import write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    out = args.output
    root = D / "phase03d-afternoon-fixed"
    file = EVAL / "approach-observer.csv"
    observer = pd.read_csv(file)
    observer = observer.loc[observer["seed"].eq(7104)]
    observer = observer.assign(window_s=observer["time_s"] // 600 * 600)
    observer.groupby(["policy", "lane_id", "phase", "window_s"]).agg(
        samples=("time_s", "size"),
        queue_p95_veh=("queue_veh", lambda x: x.quantile(0.95)),
        occupancy_max_pct=("occupancy_pct", "max"),
        occupancy_p95_pct=("occupancy_pct", lambda x: x.quantile(0.95)),
        mean_wait_s=("mean_wait_s_present", "mean"),
        last_entered=("arrived_observed_count", "max"),
        last_left=("left_observed_count", "max"),
    ).to_csv(out / "historical-7104-approaches.csv")
    topology = next(
        s
        for s in json.loads((D / "signal-network-audit.json").read_text(encoding="utf-8"))["sites"]
        if s["id"] == "2146838337"
    )
    moves = [(i, m) for i, group in topology["links"].items() for m in group]
    by_window = []
    trajectories = []
    for policy in ("fixed", "actuated", "pressure", "forecast-off", "forecast-on"):
        candidate = D / f"phase03d-afternoon-{policy}"
        demand = candidate / "demand.rou.xml"
        if sha256(root / demand.name) != sha256(demand):
            raise ValueError("Seed 7104 lacks paired demand.")
        observed = Counter()
        demand_root = ET.parse(demand).getroot()
        route_edges = {r.attrib["id"]: r.attrib["edges"] for r in demand_root.findall("route")}
        trip_routes = demand_root.findall("vehicle")
        for trip in trip_routes:
            route = trip.find("route")
            items = (
                route.attrib["edges"] if route is not None else route_edges[trip.attrib["route"]]
            ).split()
            for upstream, downstream in zip(items, items[1:], strict=False):
                observed[upstream, downstream] += 1
        for idx, movement in moves:
            trajectories.append(
                {
                    "policy": policy,
                    "link": idx,
                    **movement,
                    "scheduled_route_pair_count": observed[
                        movement["from_edge"], movement["to_edge"]
                    ],
                }
            )
        timeline = {r["time_s"]: r["lamps"] for r in rows(candidate / "signal-timeline.jsonl")}
        for rec in rows(candidate / "decisions.jsonl"):
            for idx, movement in moves:
                row = rec["lanes"].get(movement["to_lane"], {})
                by_window.append(
                    {
                        "policy": policy,
                        "window_s": rec["time_s"] // 600 * 600,
                        "link": int(idx),
                        "downstream_lane": movement["to_lane"],
                        "phase": rec["phase"],
                        "lamp": timeline[rec["time_s"]][int(idx)],
                        "downstream_occupancy_pct": row.get("occupancy_pct"),
                        "downstream_halted": row.get("halting"),
                        "phase_extension_blocked": rec["approval"]["reason"]
                        == "extension_blocked_downstream",
                        "sample_present": row.get("count") is not None,
                    }
                )
    pd.DataFrame(trajectories).to_csv(out / "historical-7104-scheduled-movements.csv", index=False)
    pd.DataFrame(by_window).groupby(
        ["policy", "window_s", "link", "downstream_lane", "phase", "lamp"]
    ).agg(
        samples=("sample_present", "size"),
        observable=("sample_present", "sum"),
        max_occupancy_pct=("downstream_occupancy_pct", "max"),
        p95_occupancy_pct=("downstream_occupancy_pct", lambda x: x.quantile(0.95)),
        max_halted=("downstream_halted", "max"),
        denied_extension_samples=("phase_extension_blocked", "sum"),
    ).to_csv(out / "historical-7104-downstream.csv")
    write_json(
        out / "historical-7104-comparison.json",
        {
            "seed": 7104,
            "source_demand_sha256": sha256(root / "demand.rou.xml"),
            "snapshot_scope": "sampled entities, no complete trajectories",
            "turn_scope": (
                "scheduled adjacent route edges, no inferred actual downstream turn count"
            ),
            "denied_extension_scope": "a site-level decision may appear in multiple movement rows",
            "source_approach_sha256": sha256(file),
        },
    )


if __name__ == "__main__":
    main()
