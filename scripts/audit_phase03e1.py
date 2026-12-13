"""Summarize routing graph and validate recorded applied updates against network identity."""

import argparse
import json
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

from scripts.run_phase03e1 import BUNDLE, FIXTURE, PLAN, V2, lines, load_demand, load_graph, verify
from scripts.run_smoke import write_json
from services.simulation.demand import CLASS_BY_TYPE


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    work = args.work.resolve()
    protocol = json.loads(PLAN.read_text(encoding="utf-8"))
    outcome = {}
    for network, folder in ((FIXTURE, work / "fixture"), (V2, BUNDLE)):
        graph = load_graph(folder, network, protocol)
        xml = ET.parse(folder / "network.net.xml").getroot()
        controlled = [x for x in xml.findall("connection") if x.get("tl")]
        counts = {
            "network_sha256": graph.sha,
            "route_guards_sha256": graph.guard_sha,
            "road_edges": len(graph.edges),
            "junctions": len(xml.findall("junction"))
            - sum(x.get("type") == "internal" for x in xml.findall("junction")),
            "internal_edges": sum(x.get("function") == "internal" for x in xml.findall("edge")),
            "turn_guards": len(graph.guards),
            "guards_by_kind": dict(
                Counter(r.get("restriction", "unspecified") for r in graph.guards)
            ),
            "controlled_links": len(controlled),
            "signal_programs": len(xml.findall("tlLogic")),
            "class_legal_edges": {k: len(v) for k, v in graph.legal.items()},
            "class_directed_turns": {k: len(v[1]) for k, v in graph.moves.items()},
            "class_lane_connections": {
                k: sum(map(len, v[1].values())) for k, v in graph.moves.items()
            },
            "applied_reports_checked": 0,
            "fixed_demand_routes_checked": 0,
        }
        for p in sorted((work / "independent" / network).glob("*/manifest.json")):
            run = p.parent
            verify(run, folder / "network.net.xml")
            schedule = load_demand(run / "demand.rou.xml")
            for rec in schedule.values():
                error = graph.validate(tuple(rec["path"]), CLASS_BY_TYPE[rec["kind"]])
                if error:
                    raise ValueError(f"Illegal original route {p.name}: {error}")
                counts["fixed_demand_routes_checked"] += 1
            for item in lines(run / "route-events.jsonl"):
                if not item.get("applied"):
                    continue
                trip = schedule[item["vehicle"]]
                path = tuple(item["actual_edges"])
                if (
                    path[0] != item["current_edge"]
                    or path[-1] != trip["path"][-1]
                    or graph.validate(path, CLASS_BY_TYPE[trip["kind"]])
                ):
                    raise ValueError("recorded route fails class or destination legality")
                counts["applied_reports_checked"] += 1
        outcome[network] = counts
    write_json(work / "evaluation/graph-audit.json", outcome)


if __name__ == "__main__":
    main()
