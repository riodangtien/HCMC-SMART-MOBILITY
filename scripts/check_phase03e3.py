"""Independent rebuild, JSON replay, historical compatibility and geometry audit."""

import argparse
import json
from pathlib import Path

from scripts.build_phase03e3 import PLAN, build
from scripts.prepare_network import sha256
from scripts.run_phase03e2 import V2, load
from scripts.run_phase03e2 import verify as verify_legacy
from scripts.run_phase03e3 import fit_one, replay_labels, verify
from scripts.run_signal_experiment import BUNDLE
from scripts.run_smoke import write_json
from services.routing.graph import RouteGraph


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("work", type=Path)
    p.add_argument("e2_work", type=Path)
    a = p.parse_args()
    work = a.work.resolve()
    check = work / "verification"
    check.mkdir()
    protocol = load(PLAN)
    rebuilt = check / "rebuilt-datasets"
    build(a.e2_work.resolve(), rebuilt)
    dataset = work / "datasets"
    check_files = (
        "A-features.csv",
        "B-features.csv",
        "C-features.csv",
        "B-junction-registry.json",
        "C-corridor-registry.json",
        "B-long-panel.csv",
        "C-long-panel.csv",
        "C-directional-imbalance.csv",
        "B-queue-auxiliary.csv",
    )
    dataset_checks = {
        name: sha256(dataset / name) == sha256(rebuilt / name) for name in check_files
    }
    models = work / "models"
    result = {}
    for family, variant in (("A", "shape"), ("B", "shape"), ("C", "shape"), ("C", "magnitude")):
        tag = f"{family}-{variant}"
        before = models / tag
        after = check / "replica" / tag
        fit_one(rebuilt, after, family, variant, protocol)
        old = verify(before)
        new = verify(after)
        result[tag] = {
            "model_id_match": old["model_id"] == new["model_id"],
            "scientific_artifact_hashes_match": old["file_sha256"] == new["file_sha256"],
            "json_replay": replay_labels(before, dataset),
        }
    graph = RouteGraph(
        BUNDLE / "network.net.xml", BUNDLE / "route-guards.json", V2, protocol["v2_sha256"]
    )
    registry = load(dataset / "C-corridor-registry.json")
    valid = [
        c
        for c in registry
        if any(
            graph.validate(tuple(c["edges"]), mode) is None for mode in ("passenger", "motorcycle")
        )
    ]
    historical = a.e2_work / "independent" / V2 / "van-thanh-v2-independent-86121-D0"
    legacy = verify_legacy(historical)
    passed = (
        all(dataset_checks.values())
        and len(valid) == len(registry)
        and legacy["status"] == "PASS"
        and all(
            x["model_id_match"] and x["scientific_artifact_hashes_match"] for x in result.values()
        )
    )
    gate = {
        "status": "PASS" if passed else "FAIL",
        "datasets": dataset_checks,
        "models": result,
        "corridor_full_route_legality": {
            "checked": len(registry),
            "passed": len(valid),
            "network": V2,
            "validation": "at least one consistent class through all turns and OSM guards",
        },
        "legacy_v4_replay": legacy,
    }
    write_json(check / "gate.json", gate)
    print(json.dumps(gate), flush=True)
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
