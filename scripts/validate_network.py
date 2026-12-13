"""Audit directed road topology, OSM direction/elevation tags, and fixed signal plans."""

import argparse
import json
import re
from collections import defaultdict, deque
from pathlib import Path
from xml.etree import ElementTree as ET

import geopandas as gpd
import sumolib
from shapely.geometry import LineString, Point

from scripts.prepare_network import ATTRIBUTION, CLASSES, load_osm, sha256, tags
from scripts.run_smoke import write_json


def validate_route(net, route: list[str], vehicle_class: str) -> None:
    if len(route) < 2:
        raise ValueError("A route must have at least two edges.")
    try:
        edges = [net.getEdge(key) for key in route]
    except KeyError as error:
        raise ValueError(f"Unknown route edge: {error}") from error
    if not all(edge.allows(vehicle_class) for edge in edges):
        raise ValueError(f"Route contains an edge restricted for {vehicle_class}.")
    for incoming, outgoing in zip(edges, edges[1:], strict=False):
        if outgoing not in incoming.getAllowedOutgoing(vehicle_class):
            raise ValueError(f"Illegal movement {incoming.getID()} → {outgoing.getID()}.")


def signal_audit(xml: ET.Element) -> dict:
    junctions = {
        lane: (node, index)
        for node in xml.findall("junction")
        for index, lane in enumerate(node.get("intLanes", "").split())
    }
    movements = defaultdict(list)
    for connection in xml.findall("connection"):
        if connection.get("tl"):
            movements[connection.get("tl")].append(connection.attrib)
    errors, conflicts, unmapped = [], [], 0
    fixed = 0
    phase_count = 0
    for plan in xml.findall("tlLogic"):
        controller = plan.attrib["id"]
        rows = movements[controller]
        if not rows or plan.get("type") != "static":
            errors.append(f"{controller}: no controls or nonstatic plan")
            continue
        fixed += 1
        expected_width = max(int(row["linkIndex"]) for row in rows) + 1
        for number, phase in enumerate(plan.findall("phase")):
            phase_count += 1
            state = phase.get("state", "")
            if (
                len(state) != expected_width
                or float(phase.get("duration", "0")) <= 0
                or any(character not in "rRyYgGoOuUs" for character in state)
            ):
                errors.append(f"{controller} phase {number}: invalid state or duration")
                continue
            protected = [row for row in rows if state[int(row["linkIndex"])] == "G"]
            for index, first in enumerate(protected):
                for second in protected[index + 1 :]:
                    a = junctions.get(first.get("via"))
                    b = junctions.get(second.get("via"))
                    if a is None or b is None:
                        unmapped += 1
                        continue
                    if a[0] is not b[0] or a[1] == b[1]:
                        continue
                    requests = {int(r.get("index")): r.get("foes") for r in a[0].findall("request")}
                    prohibited = requests.get(a[1], "")[::-1]
                    if b[1] < len(prohibited) and prohibited[b[1]] == "1":
                        conflicts.append(f"{controller} phase {number}: {a[1]} / {b[1]}")
    return {
        "static_programs": fixed,
        "phases_examined": phase_count,
        "protected_conflicts": sorted(set(conflicts)),
        "unmapped_protected_pairs": unmapped,
        "signal_errors": errors,
    }


def validate(bundle: Path, raw: Path) -> dict:
    path = bundle / "network.net.xml"
    net = sumolib.net.readNet(str(path))
    xml = ET.parse(path).getroot()
    network = gpd.read_file(bundle / "edges.geojson")
    osm, points, roads = load_osm(raw)
    issues, direction_violations, audited = [], [], 0
    connected = defaultdict(set)
    for edge in net.getEdges():
        start, end = edge.getFromNode().getID(), edge.getToNode().getID()
        connected[start].add(end)
        connected[end].add(start)
        if edge.getLength() <= 0 or edge.getSpeed() <= 0 or not edge.getLaneNumber():
            issues.append(edge.getID())
    queue = deque([next(iter(connected))])
    visited = {queue[0]}
    while queue:
        for neighbor in connected[queue.popleft()] - visited:
            queue.append(neighbor)
            visited.add(neighbor)
    grade_shared_nodes = set()
    refs_at_node = defaultdict(list)
    for way, (attributes, refs) in roads.items():
        level = attributes.get("layer")
        if level is None:
            level = (
                "1"
                if attributes.get("bridge") == "yes"
                else "-1"
                if attributes.get("tunnel") == "yes"
                else "0"
            )
        for node in refs[1:-1]:
            refs_at_node[node].append((way, level))
    for node, refs in refs_at_node.items():
        if len({level for _, level in refs}) > 1 and node in connected:
            grade_shared_nodes.add(node)
    direction_unresolved = 0
    mode_exceptions = []
    for feature in network.itertuples():
        original = roads.get(str(feature.osm_way_id))
        if original is None:
            continue
        attributes, refs = original
        oneway = attributes.get("oneway")
        if oneway not in {"yes", "1", "true", "-1"}:
            continue
        osm_shape = LineString([points[ref] for ref in refs])
        if str(feature.from_node) in refs and str(feature.to_node) in refs:
            offsets = [
                j - i
                for i, start in enumerate(refs)
                for j, end in enumerate(refs)
                if start == str(feature.from_node) and end == str(feature.to_node) and i != j
            ]
            difference = min(offsets, key=abs) if offsets else 0
        else:
            difference = osm_shape.project(Point(feature.geometry.coords[-1])) - osm_shape.project(
                Point(feature.geometry.coords[0])
            )
        if abs(difference) < 1e-8 or (
            not osm_shape.is_simple
            and not {str(feature.from_node), str(feature.to_node)}.issubset(refs)
        ):
            direction_unresolved += 1
            continue
        audited += 1
        if (difference > 0) != (oneway != "-1"):
            allowed = [mode for mode in CLASSES if net.getEdge(feature.edge_id).allows(mode)]
            if allowed and all(attributes.get(f"oneway:{mode}") == "no" for mode in allowed):
                mode_exceptions.append(feature.edge_id)
            else:
                direction_violations.append(feature.edge_id)
    ignored_ids = set(
        re.findall(
            r"Ignoring restriction relation '(\d+)'",
            (bundle / "netconvert.log").read_text(encoding="utf-8"),
        )
    )
    guards = []
    unresolved = []
    for relation in osm.findall("relation"):
        key = relation.get("id")
        if key not in ignored_ids:
            continue
        data = tags(relation)
        restriction = data.get("restriction") or data.get("restriction:conditional", "")
        members = relation.findall("member")
        lookup = defaultdict(list)
        for member in members:
            lookup[member.get("role")].append((member.get("type"), member.get("ref")))
        via = lookup["via"]
        if (
            restriction.startswith("no_")
            and len(lookup["from"]) == 1
            and len(lookup["to"]) == 1
            and via
            and (all(t == "way" for t, _ in via) or via[0][0] == "node" and len(via) == 1)
        ):
            guards.append(
                {
                    "relation_id": key,
                    "restriction": restriction,
                    "from_way": lookup["from"][0][1],
                    "to_way": lookup["to"][0][1],
                    "via_ways": [ref for typ, ref in via if typ == "way"],
                    "via_node": via[0][1] if via[0][0] == "node" else None,
                }
            )
        else:
            unresolved.append(key)
    write_json(
        bundle / "route-guards.json",
        {"policy": "prohibit all hours and classes", "restrictions": guards},
    )
    signal = signal_audit(xml)
    lanes = {lane.getID() for edge in net.getEdges() for lane in edge.getLanes()}
    det = ET.parse(bundle / "detectors.add.xml").getroot()
    unknown = sorted({item.get("lane") for item in det.findall("laneAreaDetector")} - lanes)
    if network.crs.to_epsg() != 4326 or not network.is_valid.all():
        issues.append("invalid GeoJSON geometry or unexpected CRS")
    if not signal["static_programs"]:
        issues.append("missing static signals")
    if len(visited) != len(connected):
        issues.append("network has more than one weak component")
    if (
        issues
        or direction_violations
        or unknown
        or signal["signal_errors"]
        or signal["protected_conflicts"]
    ):
        status = "FAIL"
    else:
        status = "PASS"
    return {
        "status": status,
        "attribution": ATTRIBUTION,
        "raw_sha256": sha256(raw),
        "network_sha256": sha256(path),
        "topology_nodes": len(connected),
        "weak_component_nodes": len(visited),
        "nodes_degree_1": sum(len(neighbors) == 1 for neighbors in connected.values()),
        "directed_edges": len(network),
        "invalid_or_disconnected": issues,
        "two_direction_osm_tags_edges": int(network["oneway_osm"].isin(["no", "0"]).sum()),
        "oneway_edges_audited": audited,
        "oneway_projection_unresolved": direction_unresolved,
        "oneway_directions_reversed": sorted(direction_violations),
        "osm_mode_exempt_edges": sorted(mode_exceptions),
        "ignored_osm_restrictions_guarded": [row["relation_id"] for row in guards],
        "ignored_osm_restrictions_unresolved": sorted(set(unresolved)),
        "route_guards_sha256": sha256(bundle / "route-guards.json"),
        "grade_shared_interior_nodes_review": sorted(grade_shared_nodes),
        "unknown_detector_lanes": unknown,
        **signal,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--raw", type=Path, required=True)
    args = parser.parse_args()
    result = validate(args.bundle, args.raw)
    write_json(args.bundle / "validation.json", result)
    print(json.dumps(result, ensure_ascii=True))
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
