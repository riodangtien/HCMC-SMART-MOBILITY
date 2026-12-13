"""Audit simulated signal topology and admit only verified native programs."""

import argparse
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from xml.etree import ElementTree as ET

import sumolib

from scripts.prepare_network import sha256
from scripts.run_smoke import ROOT, write_json


def active(state):
    return {i for i, value in enumerate(state) if value == "G"}


def qualify(site):
    """Require a single junction and protected greens with full native clearances."""
    phases = site["phases"]
    reasons = []
    if len(site["junction_ids"]) != 1:
        reasons.append("junction_scope_unverified")
    if site["program_type"] != "static" or site["offset_s"] != 0:
        reasons.append("static_zero_offset_required")
    if site["pedestrian_links"]:
        reasons.append("pedestrian_conflicts_need_validation")
    if site["unknown_links"]:
        reasons.append("missing_foe_index")
    if len({item["state"] for item in phases if active(item["state"])}) < 2:
        reasons.append("fewer_than_two_distinct_protected_greens")
    if not site["all_incoming_lanes_have_e2"]:
        reasons.append("incomplete_e2_lane_coverage")
    width = len(site["links"])
    if set(site["links"]) != set(range(width)) or any(
        len(p["state"]) != width
        or set(p["state"]) - set("Gry")
        or p["duration_s"] < 1
        or p["duration_s"] != int(p["duration_s"])
        or p["next"] != (i + 1) % len(phases)
        for i, p in enumerate(phases)
    ):
        reasons.append("unsupported_program_or_transition")
        return sorted(set(reasons))
    if not phases or not active(phases[0]["state"]):
        reasons.append("first_phase_not_protected_green")
    for idx, phase in enumerate(phases):
        state = phase["state"]
        if active(state):
            if "y" in state or any(
                a in active(state) and b in active(state) for a, b in site["foes"]
            ):
                reasons.append("protected_green_conflict")
            nxt = phases[phase["next"]]["state"]
            if nxt != "".join("y" if char == "G" else "r" for char in state):
                reasons.append("missing_native_yellow")
        elif "y" in state:
            nxt = phases[phase["next"]]["state"]
            if not active(nxt) and set(nxt) != {"r"}:
                reasons.append("unverified_clearance_sequence")
        elif not active(phases[(idx + 1) % len(phases)]["state"]):
            reasons.append("unverified_all_red_sequence")
    return sorted(set(reasons))


def read_network(network, detector_path, focus_path=None):
    tree = ET.parse(network)
    root = tree.getroot()
    net = sumolib.net.readNet(str(network), withInternal=True, withFoes=True)
    lengths = {
        lane.getID(): lane.getLength() for edge in net.getEdges() for lane in edge.getLanes()
    }
    pedestrian_lanes = {
        lane.getID()
        for edge in net.getEdges()
        if edge.getFunction() in ("crossing", "walkingarea")
        for lane in edge.getLanes()
    }
    detector_map = defaultdict(list)
    for d in ET.parse(detector_path).getroot().findall("laneAreaDetector"):
        detector_map[d.attrib["lane"]].append(d.attrib["id"])
    by_id = defaultdict(lambda: defaultdict(list))
    for c in root.findall("connection"):
        attr = c.attrib
        if "tl" not in attr:
            continue
        incoming = net.getEdge(attr["from"])
        outgoing = net.getEdge(attr["to"])
        lane_in = f"{attr['from']}_{attr['fromLane']}"
        lane_out = f"{attr['to']}_{attr['toLane']}"
        index = int(attr["linkIndex"])
        movement = next(
            (
                row
                for row in incoming.getOutgoing().get(outgoing, [])
                if row.getTLLinkIndex() == index
                and row.getViaLaneID() == attr.get("via")
                and row.getFromLane().getID() == lane_in
                and row.getToLane().getID() == lane_out
            ),
            None,
        )
        by_id[attr["tl"]][index].append(
            {
                "from_lane": lane_in,
                "to_lane": lane_out,
                "from_edge": attr["from"],
                "to_edge": attr["to"],
                "junction_id": incoming.getToNode().getID(),
                "request_index": movement.getJunctionIndex() if movement else -1,
                "via_lane": attr.get("via", ""),
                "direction": attr.get("dir"),
                "detectors": sorted(detector_map[lane_in]),
                "downstream_storage_veh_proxy": max(1, int(lengths[lane_out] / 7.5)),
                "pedestrian_crossing_modeled": bool(
                    {lane_in, lane_out, attr.get("via")} & pedestrian_lanes
                ),
            }
        )
    sites = []
    for logic in root.findall("tlLogic"):
        id_ = logic.attrib["id"]
        rows = logic.findall("phase")
        phases = [
            {
                "phase": i,
                "duration_s": float(x.get("duration")),
                "state": x.get("state"),
                "next": int(x.get("next", str((i + 1) % len(rows))).split()[0]),
                "explicit_next": x.get("next"),
            }
            for i, x in enumerate(rows)
        ]
        links = dict(sorted(by_id[id_].items()))
        movements = [(idx, m) for idx, matches in links.items() for m in matches]
        foes, unknown = set(), []
        for idx, movement in movements:
            if movement["request_index"] < 0:
                unknown.append(idx)
        for (i, a), (j, b) in combinations(movements, 2):
            if (
                a["junction_id"] != b["junction_id"]
                or min(a["request_index"], b["request_index"]) < 0
            ):
                continue
            node = net.getNode(a["junction_id"])
            if node.areFoes(a["request_index"], b["request_index"]) or node.areFoes(
                b["request_index"], a["request_index"]
            ):
                foes.add((i, j))
        site = {
            "id": id_,
            "program_id": logic.get("programID"),
            "program_type": logic.get("type"),
            "offset_s": float(logic.get("offset", 0)),
            "phases": phases,
            "foes": sorted(foes),
            "junction_ids": sorted({m["junction_id"] for _, m in movements}),
            "links": links,
            "unknown_links": sorted(set(unknown)),
            "pedestrian_links": sorted(
                {i for i, m in movements if m["pedestrian_crossing_modeled"]}
            ),
            "all_incoming_lanes_have_e2": bool(movements)
            and all(m["detectors"] for _, m in movements),
        }
        site["excluded_reasons"] = qualify(site)
        sites.append(site)
    duplicate_ids = {a["id"] for a, b in combinations(sites, 2) if a["id"] == b["id"]}
    for site in sites:
        if site["id"] in duplicate_ids:
            site["excluded_reasons"].append("multiple_native_programs")
    focus = []
    if focus_path:
        import json

        for area in json.loads(focus_path.read_text(encoding="utf-8-sig"))["focus"]:
            try:
                node = net.getNode(area["osm_node"])
            except KeyError:
                node = None
            direct = [s["id"] for s in sites if area["osm_node"] in s["junction_ids"]]
            focus.append(
                {
                    **area,
                    "direct_controllers": direct,
                    "sumo_junction_type": node.getType() if node else None,
                }
            )
    return {
        "network_sha256": sha256(network),
        "detectors_sha256": sha256(detector_path),
        "nodes": len(root.findall("junction"))
        - sum(j.get("type") == "internal" for j in root.findall("junction")),
        "directed_edges": len(net.getEdges(withInternal=False)),
        "controllers": len(by_id),
        "detectors_e2": sum(map(len, detector_map.values())),
        "focus": focus,
        "sites": sites,
        "eligible": [s["id"] for s in sites if not s["excluded_reasons"]],
        "provenance": {
            "field_observed": [],
            "network_and_program": "inferred from OSM/SUMO v2",
            "detectors_and_timings": "synthetic simulation configuration",
            "storage_veh": "synthetic 7.5 m per vehicle; uncalibrated",
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--focus", type=Path, default=ROOT / "datasets/metadata/van-thanh-study.json"
    )
    opts = parser.parse_args()
    audit = read_network(
        opts.bundle / "network.net.xml", opts.bundle / "detectors.add.xml", opts.focus
    )
    write_json(opts.output, audit)
    print({k: v for k, v in audit.items() if k not in ("sites", "focus")})


if __name__ == "__main__":
    main()
