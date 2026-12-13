"""Rerun two registered fixture policies and compare scientific streams."""

import argparse
import json
from pathlib import Path

from scripts.audit_phase03e0 import rows
from scripts.prepare_network import sha256
from scripts.run_phase03e0 import PLAN, SITES, build, one, verify
from scripts.run_smoke import write_json


def stable_decisions(path):
    for row in rows(path):
        yield {k: v for k, v in row.items() if k not in ("decision_latency_ms", "run_id")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    work = args.work.resolve()
    root = args.output.resolve() if args.output else work / "repro"
    bundle = root / "fixture"
    build(bundle)
    same_graph = sha256(bundle / "network.net.xml") == sha256(work / "fixture/network.net.xml")
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    case = {"profile": "morning", "load": 500, "seed": 83211}
    checks = {"network": same_graph, "runs": {}}
    for policy in ("fixed", "forecast-on"):
        name = f"morning-500-{case['seed']}-{policy}"
        previous = work / "independent" / name
        current = root / "replicas" / name
        manifest = one(bundle, current, plan, "replica", case, policy)
        if manifest["status"] != "completed":
            raise RuntimeError(manifest.get("error"))
        verify(current)
        before = json.loads((previous / "kpi.json").read_text(encoding="utf-8"))
        after = json.loads((current / "kpi.json").read_text(encoding="utf-8"))
        for group in (after, *after["by_class"].values()):
            group.pop("weighted_person_delay_s", None)
        arm = {
            "demand": sha256(current / "demand.rou.xml") == sha256(previous / "demand.rou.xml"),
            "kpi_original_fields": before == after,
            "event_stream": sha256(current / "events.jsonl") == sha256(previous / "events.jsonl"),
        }
        for site in SITES:
            a, b = (d / "junctions" / site for d in (previous, current))
            for stream in ("signal-timeline", "closed-minutes"):
                filename = f"{stream}.jsonl"
                arm[f"{site}-{stream}"] = sha256(a / filename) == sha256(b / filename)
            arm[f"{site}-decision"] = list(stable_decisions(a / "decisions.jsonl")) == list(
                stable_decisions(b / "decisions.jsonl")
            )
        checks["runs"][policy] = arm
    passed = same_graph and all(all(x.values()) for x in checks["runs"].values())
    write_json(root / "reproducibility.json", {"status": "PASS" if passed else "FAIL", **checks})
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
