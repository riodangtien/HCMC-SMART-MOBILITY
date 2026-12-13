"""Create derived overload diagnostics without writing to source run directories."""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

import geopandas as gpd
import pandas as pd
import sumolib

from scripts.prepare_network import sha256
from scripts.run_smoke import write_json

TELEPORT = re.compile(
    r"Teleporting vehicle '([^']+)'; (.*?), lane='([^']+)',(?:.*? )?time=([0-9]+(?:\.[0-9]+)?)"
)


def diagnose(run: Path, bundle: Path) -> dict:
    manifest_file = run / "manifest.json"
    manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    metadata = json.loads((bundle / "network-metadata.json").read_text(encoding="utf-8"))
    if metadata["network_sha256"] != manifest["network_sha256"]:
        raise ValueError("Mismatch between diagnostic run and bundle.")
    raw = (run / "sumo-errors.log").read_text(encoding="utf-8", errors="replace")
    events = [
        (vehicle, cause, lane.rsplit("_", 1)[0], float(t))
        for vehicle, cause, lane, t in TELEPORT.findall(raw)
    ]
    queue = pd.read_parquet(run / "queue-series.parquet")
    qnames = ["junction_id", "edge_id", "queue_max_m", "begin_s", "lane_id"]
    trips = pd.read_parquet(run / "trips.parquet")
    departures = (
        trips.assign(quarter=(trips["schedule_s"] // 900).astype(int))
        .groupby("quarter", as_index=False)
        .agg(
            scheduled=("vehicle_id", "size"),
            inserted=("departure_s", "count"),
            finished=("completed", "sum"),
        )
    )
    delays = trips["departure_s"] - trips["schedule_s"]
    edges = pd.read_parquet(run / "edge-series.parquet")
    roads = gpd.read_file(bundle / "edges.geojson").set_index("edge_id")
    names = roads["name"].fillna("").to_dict()
    limits = roads["speed_sumo_mps"]
    slow = edges.loc[
        (edges.vehicle_seconds >= 30) & (edges.speed_mps < 0.5 * edges.edge_id.map(limits))
    ]
    by_minute = {int(end): set(part.edge_id) for end, part in slow.groupby("end_s")}
    network = sumolib.net.readNet(str(bundle / "network.net.xml"))
    successors = {
        edge.getID(): {next_edge.getID() for next_edge in edge.getOutgoing()}
        for edge in network.getEdges()
    }
    neighbor_counts = []
    for end, current in sorted(by_minute.items()):
        previous = by_minute.get(end - 60, set())
        if end % 60 or not previous:
            continue
        new = current - previous
        adjacent = {dst for edge in previous for dst in successors.get(edge, set())}
        neighbor_counts.append((end, len(current), len(new), len(new & adjacent)))
    speed = edges.assign(ds=edges["speed_mps"] * edges["vehicle_seconds"])
    bins = speed.groupby("end_s").agg(ds=("ds", "sum"), exposure=("vehicle_seconds", "sum"))
    low_interval = (
        bins.loc[bins["exposure"] > 0, "ds"] / bins.loc[bins["exposure"] > 0, "exposure"] * 3.6
    )
    stages = pd.cut(
        [event[3] for event in events], bins=[-1, 900, 1800, 2700, 3600, 4500, 5400, 6300, 1e9]
    )
    top_edges = [
        {"edge_id": edge, "name": names.get(edge), "starts": count}
        for edge, count in Counter(row[2] for row in events).most_common(15)
    ]
    return {
        "run_id": manifest["run_id"],
        "source_manifest_sha256": sha256(manifest_file),
        "inputs": manifest["input_sha256"],
        "network_sha256": manifest["network_sha256"],
        "cutoff_steps": manifest["steps"],
        "end_reason": manifest["end_reason"],
        "summarized_kpi": manifest["kpi"],
        "top_teleport_edges": top_edges,
        "teleport_causes_log": dict(Counter(row[1] for row in events)),
        "teleport_count_from_text": len(events),
        "teleports_by_period": {str(key): int(value) for key, value in Counter(stages).items()},
        "top_distinct_queues": (
            queue.dropna(subset=["queue_max_m"])
            .sort_values("queue_max_m", ascending=False)
            .drop_duplicates(["junction_id", "edge_id"])
            .head(12)[qnames]
            .to_dict("records")
        ),
        "departures_by_planned_quarter": departures.to_dict("records"),
        "insertion_delay_p95_s": None if delays.dropna().empty else float(delays.quantile(0.95)),
        "lowest_exposure_weighted_speed_kmh_by_end_s": {
            str(int(key)): float(value) for key, value in low_interval.nsmallest(10).items()
        },
        "resources": manifest["resources"],
        "runtime_seconds": manifest["runtime_seconds"],
        "detector_end_join_note": "Queue values are lane detector interval maxima.",
        "slow_downstream_association": {
            "definition": "new slow edges directly downstream of a slow edge in the previous "
            "minute; speed <50% of limit and exposure >=30 vehicle seconds",
            "total_new_slow_edges": sum(row[2] for row in neighbor_counts),
            "total_new_direct_downstream_slow_edges": sum(row[3] for row in neighbor_counts),
            "peak_simultaneously_slow_edges": max((row[1] for row in neighbor_counts), default=0),
            "measurements": [
                dict(
                    zip(("end_s", "slow_edges", "new_slow", "direct_downstream"), row, strict=True)
                )
                for row in neighbor_counts
            ],
        },
        "route_pool_sizes": manifest["demand"]["route_pool_size"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("runs", type=Path, nargs="+")
    args = parser.parse_args()
    args.target.mkdir(parents=True, exist_ok=False)
    for run in args.runs:
        result = diagnose(run, args.bundle)
        write_json(args.target / f"{run.name}.json", result)
        print(run.name, result["teleport_count_from_text"])


if __name__ == "__main__":
    main()
