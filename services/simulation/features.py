"""Export a directed graph and a leakage-aware split plan for later forecasting."""

import argparse
import json
from pathlib import Path

import pandas as pd
import sumolib

from scripts.prepare_network import sha256
from scripts.run_smoke import write_json
from services.simulation.kpi import export_frame


def chronological_plan(timestamps: list[int], horizon_s: int) -> dict:
    times = sorted(set(timestamps))
    if horizon_s <= 0 or len(times) < 6:
        raise ValueError("A positive horizon and at least six distinct intervals are required.")
    first_cut, second_cut = times[int(len(times) * 0.60)], times[int(len(times) * 0.80)]
    partitions = {
        "train": [t for t in times if t + horizon_s < first_cut],
        "validation": [t for t in times if t >= first_cut and t + horizon_s < second_cut],
        "test": [t for t in times if t >= second_cut and t + horizon_s <= times[-1]],
    }
    return {
        "forecast_horizon_s": horizon_s,
        "embargo_at_boundaries_s": horizon_s,
        "boundaries_s": [first_cut, second_cut],
        "partitions": {
            name: {
                "start_s": rows[0] if rows else None,
                "end_s": rows[-1] if rows else None,
                "intervals": len(rows),
            }
            for name, rows in partitions.items()
        },
        "status": "READY_FOR_SPLIT" if all(partitions.values()) else "INSUFFICIENT_HORIZON",
        "label_rule": "Join future target on identical edge ID and exact t + forecast_horizon_s.",
        "fit_rule": "Fit encoders, imputation and scaling in training only.",
        "coverage": "Empty edges are omitted by SUMO. Preserve missing coverage when densifying.",
    }


def prepare_features(bundle: Path, run: Path, output: Path, horizon_s: int) -> dict:
    network_path = bundle / "network.net.xml"
    manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
    if manifest["status"] != "completed" or manifest["network_sha256"] != sha256(network_path):
        raise ValueError("Feature export requires a completed run from this network.")
    graph = sumolib.net.readNet(str(network_path))
    nodes = pd.DataFrame(
        [
            {"node_id": node.getID(), "x_m": node.getCoord()[0], "y_m": node.getCoord()[1]}
            for node in sorted(graph.getNodes(), key=lambda node: node.getID())
        ]
    )
    edges = sorted(graph.getEdges(), key=lambda edge: edge.getID())
    links = pd.DataFrame(
        [
            {
                "edge_id": edge.getID(),
                "from_node": edge.getFromNode().getID(),
                "to_node": edge.getToNode().getID(),
                "length_m": edge.getLength(),
            }
            for edge in edges
        ]
    )
    adjacency = pd.DataFrame(
        [
            {"edge_id": edge.getID(), "next_edge_id": following.getID()}
            for edge in edges
            for following in sorted(edge.getOutgoing(), key=lambda edge: edge.getID())
        ]
    ).drop_duplicates()
    frame = pd.read_parquet(run / "edge-series.parquet")
    plan = chronological_plan([int(value) for value in frame["end_s"]], horizon_s)
    output.mkdir(parents=True, exist_ok=False)
    for name, table in (
        ("graph-nodes", nodes),
        ("graph-edges", links),
        ("graph-adjacency", adjacency),
        ("edge-features", frame),
    ):
        export_frame(output, name, table)
    plan["source_run_id"] = manifest["run_id"]
    plan["network_sha256"] = manifest["network_sha256"]
    plan["graph"] = {"nodes": len(nodes), "edges": len(links), "adjacencies": len(adjacency)}
    write_json(output / "temporal-split.json", plan)
    return plan


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--horizon-s", type=int, default=300)
    args = parser.parse_args()
    print(prepare_features(args.bundle, args.run, args.target, args.horizon_s))


if __name__ == "__main__":
    main()
