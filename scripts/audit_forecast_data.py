"""Audit unmodified Phase 02 forecast data and verify explicit indexed graph edges."""

import argparse
import json
from pathlib import Path

import pandas as pd

from scripts.prepare_network import sha256
from scripts.run_smoke import write_json
from services.ai_engine.dataset import audit_frame, graph_inputs


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graph", type=Path, required=True)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    args = parser.parse_args()
    source = args.graph / "edge-features.parquet"
    raw = pd.read_parquet(source)
    graph = graph_inputs(args.graph, args.bundle)
    manifest = json.loads((args.run / "manifest.json").read_text(encoding="utf-8"))
    result = audit_frame(raw, set(graph["edges"].edge_id), manifest["steps"])
    result.update(
        {
            "source_sha256": sha256(source),
            "source_run_id": manifest["run_id"],
            "steps": manifest["steps"],
            "end_reason": manifest["end_reason"],
            "teleports": manifest["kpi"]["teleport_starts"],
            "incomplete": manifest["kpi"]["unfinished_vehicles"],
            "node_count": len(graph["nodes"]),
            "directed_adjacency": len(graph["adjacency"]),
            "spatial_adjacency": len(graph["spatial"]),
            "graph_hash": graph["hash"],
            "coverage_policy": "missing and invalid are not zero; distinguish zero from missing",
            "phase02_split": json.loads((args.graph / "temporal-split.json").read_text()),
        }
    )
    if args.target.exists():
        raise FileExistsError(args.target)
    write_json(args.target, result)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
