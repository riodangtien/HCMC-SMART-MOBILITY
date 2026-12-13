"""Separate fixture diagnostic observing both branches under the same schedule."""

import argparse
import json
from pathlib import Path

import pandas as pd

from scripts.phase03e1_fixture import demand
from scripts.prepare_network import sha256
from scripts.run_phase03e1 import FIXTURE, PLAN, ROOT, lines, load_graph, one, verify
from scripts.run_smoke import write_json

DIAGNOSTIC = ROOT / "simulation/configs/phase03e1-fixture-observability.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    root = args.work.resolve()
    out = root / "full-edge-diagnostic"
    out.mkdir()
    shared = out / "demand"
    shared.mkdir()
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    debug = json.loads(DIAGNOSTIC.read_text(encoding="utf-8"))
    fixture = root / "fixture"
    graph = load_graph(fixture, FIXTURE, plan)
    load, seed = debug["load"], debug["seed"]
    demand(fixture, shared, load, seed)
    checks = []
    outcomes = []
    for name, p, c in debug["arms"]:
        label = f"{name}-p{int(p * 100)}-c{int(c * 100)}"
        folder = out / label
        manifest = one(
            fixture,
            shared,
            folder,
            graph,
            plan,
            {
                "load": load,
                "seed": seed,
                "cutoff": plan["networks"][FIXTURE]["cutoff_s"],
                "stage": "full-edge-diagnostic",
                "diagnostic_sha256": sha256(DIAGNOSTIC),
            },
            [name, p, c],
            extra_observed_edges=graph.edges,
        )
        checks.append(verify(folder, fixture / "network.net.xml"))
        if manifest["status"] != "completed" or manifest.get("safety_issue"):
            write_json(
                out / "stage.json",
                {"status": "FAIL", "runs": checks, "issue": manifest.get("error")},
            )
            raise SystemExit(1)
        edges = pd.read_csv(folder / "routing-edges.csv")
        kpi = json.loads((folder / "routing-kpi.json").read_text(encoding="utf-8"))
        observations = list(lines(folder / "observation-minutes.jsonl"))
        for edge in debug["measures"]:
            e = edges.loc[edges["edge_id"].eq(edge)]
            halted = [row["halted_at_close"].get(edge) for row in observations]
            samples = [x for x in halted if x is not None]
            outcomes.append(
                {
                    "arm": label,
                    "edge": edge,
                    "window_samples": len(samples),
                    "halted_max_sampled": max(samples, default=None),
                    "entered": int(e["entered_veh"].sum()),
                    "waiting_vehicle_s": float(e["waiting_vehicle_s"].sum()),
                    "completion": kpi["completion_rate"],
                    "system_time_lower_bound_s": kpi["mean_system_time_lower_bound_s"],
                }
            )
    pd.DataFrame(outcomes).to_csv(out / "branch-queues.csv", index=False)
    write_json(
        out / "stage.json",
        {"status": "PASS", "runs": checks, "scope": "separate synthetic fixture diagnostic"},
    )


if __name__ == "__main__":
    main()
