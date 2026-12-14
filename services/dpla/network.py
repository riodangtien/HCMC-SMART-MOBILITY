"""Build and qualify the isolated bidirectional SUMO network from PlainXML."""

import json
import math
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from xml.etree import ElementTree as ET

import sumolib

from scripts.prepare_network import sha256
from scripts.run_smoke import ROOT, sumo_binary, write_json
from services.signal_control.network import read_network

PLAN = ROOT / "simulation/configs/phase03f2-preregister.json"
NORMAL_CLASSES = ("passenger", "motorcycle", "bus", "emergency", "hov", "coach", "delivery")
NETWORK = "dpla-lab-v1"
LANE = "main_e_2"
MANIFEST = "network-manifest.json"
NODES = {
    "west": (0, 0),
    "split_w": (145, 0),
    "j1": (310, 0),
    "j2": (570, 0),
    "split_e": (735, 0),
    "east": (880, 0),
    "n1": (310, 190),
    "s1": (310, -190),
    "n2": (570, 190),
    "s2": (570, -190),
    "bn1": (200, 310),
    "bn2": (680, 310),
}
MAIN_E = ("origin_e", "approach_e", "main_e", "leave_e", "destination_e")
MAIN_W = ("origin_w", "approach_w", "main_w", "leave_w", "destination_w")
ALT_E = ("origin_e", "alt1_e", "alt2_e", "alt3_e", "destination_e")
ALT_W = ("origin_w", "alt1_w", "alt2_w", "alt3_w", "destination_w")
CROSS = (("cross1_n", "cross1_s"), ("cross2_s", "cross2_n"))
ROUTES = (MAIN_E, MAIN_W, *CROSS)


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def xml(path, root):
    ET.indent(root)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def elements(directory):
    nodes = ET.Element("nodes")
    for id_, values in NODES.items():
        ET.SubElement(
            nodes,
            "node",
            id=id_,
            x=str(values[0]),
            y=str(values[1]),
            type="traffic_light" if id_ in ("j1", "j2") else "priority",
        )
    xml(directory / "nodes.nod.xml", nodes)
    edges = ET.Element("edges")
    main_nodes = ("west", "split_w", "j1", "j2", "split_e", "east")
    alt_nodes = ("split_w", "bn1", "bn2", "split_e")
    edge_count = {}
    for forward, reverse, path, size, speed in (
        (MAIN_E, MAIN_W, main_nodes, 3, 15),
        (ALT_E[1:-1], ALT_W[1:-1], alt_nodes, 2, 16),
        (CROSS[0], tuple(reversed(("cross1_n_rev", "cross1_s_rev"))), ("n1", "j1", "s1"), 1, 12),
        (CROSS[1], tuple(reversed(("cross2_s_rev", "cross2_n_rev"))), ("s2", "j2", "n2"), 1, 12),
    ):
        for names, chain in ((forward, path), (reverse, path[::-1])):
            for e, a, b in zip(names, chain[:-1], chain[1:], strict=True):
                ET.SubElement(
                    edges,
                    "edge",
                    {
                        "id": e,
                        "from": a,
                        "to": b,
                        "numLanes": str(size),
                        "priority": str(size),
                        "speed": str(speed),
                        "spreadType": "right",
                        "allow": " ".join(NORMAL_CLASSES),
                    },
                )
                edge_count[e] = size
    xml(directory / "edges.edg.xml", edges)
    connections = ET.Element("connections")
    for route in (
        MAIN_E,
        MAIN_W,
        ALT_E,
        ALT_W,
        *CROSS,
        ("cross1_s_rev", "cross1_n_rev"),
        ("cross2_n_rev", "cross2_s_rev"),
    ):
        for a, b in zip(route[:-1], route[1:], strict=True):
            for i in range(min(edge_count[a], edge_count[b])):
                ET.SubElement(
                    connections,
                    "connection",
                    {"from": a, "to": b, "fromLane": str(i), "toLane": str(i)},
                )
    xml(directory / "connections.con.xml", connections)


def fix_signals_and_detectors(directory):
    path = directory / "network.net.xml"
    root = ET.parse(path).getroot()
    controls = set()
    for logic in root.findall("tlLogic"):
        phase_states = [p.get("state") for p in logic.findall("phase") if "G" in p.get("state")]
        if len(phase_states) != 2 or any(set(s) - {"G", "r"} for s in phase_states):
            raise ValueError("unexpected_native_signal_layout")
        for phase in list(logic):
            logic.remove(phase)
        for state in phase_states:
            ET.SubElement(logic, "phase", duration="22", state=state)
            ET.SubElement(
                logic, "phase", duration="3", state="".join("y" if c == "G" else "r" for c in state)
            )
            ET.SubElement(logic, "phase", duration="2", state="r" * len(state))
        controls.add(logic.get("id"))
    if controls != {"j1", "j2"}:
        raise ValueError("fixture_requires_two_tls")
    xml(path, root)
    incoming = {
        f"{c.get('from')}_{c.get('fromLane')}"
        for c in root.findall("connection")
        if c.get("tl") in controls
    }
    additional = ET.Element("additional")
    for idx, lane in enumerate(sorted(incoming)):
        ET.SubElement(
            additional,
            "laneAreaDetector",
            id=f"queue-{idx}",
            lane=lane,
            pos="-82",
            length="80",
            file="queue-intervals.xml",
            period="60",
        )
    for idx in range(3):
        ET.SubElement(
            additional,
            "inductionLoop",
            id=f"flow-{idx}",
            lane=f"main_e_{idx}",
            pos="2",
            file="flow-intervals.xml",
            period="60",
        )
    xml(directory / "detectors.add.xml", additional)


def build(directory):
    directory.mkdir(parents=True)
    elements(directory)
    cmd = [
        sumo_binary("netconvert"),
        "--node-files",
        "nodes.nod.xml",
        "--edge-files",
        "edges.edg.xml",
        "--connection-files",
        "connections.con.xml",
        "--output-file",
        "network.net.xml",
        "--no-turnarounds",
        "true",
        "--tls.default-type",
        "static",
    ]
    result = subprocess.run(cmd, cwd=directory, capture_output=True, text=True)
    (directory / "netconvert.log").write_text(result.stdout + result.stderr, encoding="utf-8")
    result.check_returncode()
    fix_signals_and_detectors(directory)
    write_json(directory / "route-guards.json", {"restrictions": [], "scope": NETWORK})
    write_json(
        directory / MANIFEST,
        {
            "schema_version": 1,
            "network_version": NETWORK,
            "purpose": "SYNTHETIC_RESEARCH_SIMULATION",
            "coordinates": "local metres; arbitrary synthetic origin; no CRS mapping",
            "source": "PlainXML elements and netconvert 1.29 protocol",
            "network_sha256": sha256(directory / "network.net.xml"),
            "files": {p.name: sha256(p) for p in sorted(directory.iterdir())},
        },
    )
    return audit(directory, load_json(PLAN)["reference"])


@dataclass(frozen=True)
class Geometry:
    network_hash: str
    lane: str
    direction: str
    length_m: float
    storage_veh_proxy: int
    shape_xy: tuple
    entry_signal: str
    entry_indices: tuple
    via_lanes: tuple
    flow_detectors: tuple
    baseline_permissions: tuple


def audit(directory: Path, settings):
    meta = load_json(directory / MANIFEST)
    if meta["network_version"] != NETWORK or meta["purpose"] != "SYNTHETIC_RESEARCH_SIMULATION":
        raise ValueError("out_of_scope_network")
    required = {"network.net.xml", "detectors.add.xml", "route-guards.json"}
    if not required <= meta["files"].keys():
        raise ValueError("fixture_manifest_missing_inputs")
    for name, checksum in meta["files"].items():
        path = (directory / name).resolve()
        if path.parent != directory.resolve() or sha256(path) != checksum:
            raise ValueError("fixture_manifest_hash_mismatch")
    path, detectors = directory / "network.net.xml", directory / "detectors.add.xml"
    net = sumolib.net.readNet(str(path), withInternal=True)
    lane = net.getLane(LANE)
    middle = lane.getEdge()
    reverse = net.getEdge("main_w")
    shape = tuple(tuple(map(float, xy)) for xy in lane.getShape())
    baseline = tuple(sorted(c for c in NORMAL_CLASSES if lane.allows(c)))
    if meta["network_sha256"] != sha256(path):
        raise ValueError("network_hash_mismatch")
    if min(middle.getLaneNumber(), reverse.getLaneNumber()) < settings["lanes_each_direction_min"]:
        raise ValueError("insufficient_lane_count")
    if (
        middle.getFromNode().getID(),
        middle.getToNode().getID(),
        reverse.getFromNode().getID(),
        reverse.getToNode().getID(),
    ) != ("j1", "j2", "j2", "j1"):
        raise ValueError("invalid_direction")
    if (
        len(shape) < 2
        or not all(math.isfinite(n) for xy in shape for n in xy)
        or shape[0][0] >= shape[-1][0]
        or lane.getLength() < 100
        or lane.getWidth() < 3.0
        or lane.getIndex() != middle.getLaneNumber() - 1
    ):
        raise ValueError("invalid_managed_geometry")
    opposing = reverse.getLanes()[-1].getShape()
    if (
        abs(sum(p[1] for p in shape) / len(shape) - sum(p[1] for p in opposing) / len(opposing))
        + 0.01
        < lane.getWidth()
    ):
        raise ValueError("opposing_geometry_conflict")
    if set(baseline) != set(NORMAL_CLASSES):
        raise ValueError("invalid_baseline_permissions")
    links = lane.getOutgoing()
    if len(links) != 1 or links[0].getToLane().getEdge().getID() != "leave_e":
        raise ValueError("unverified_exit_connectivity")
    for neighbor in middle.getLanes()[:2]:
        if not all(neighbor.allows(cls) for cls in NORMAL_CLASSES) or not any(
            c.getToLane().getEdge().getID() == "leave_e" for c in neighbor.getOutgoing()
        ):
            raise ValueError("general_traffic_alternative_missing")
    loops = {
        row.get("id"): row.get("lane")
        for row in ET.parse(detectors).getroot().findall("inductionLoop")
    }
    if loops != {f"flow-{i}": f"main_e_{i}" for i in range(3)}:
        raise ValueError("incomplete_flow_detector_coverage")
    audit_rows = read_network(path, detectors)
    if set(audit_rows["eligible"]) != {"j1", "j2"}:
        raise ValueError(f"protected_signal_program_required:{audit_rows['sites']}")
    entry = next(row for row in audit_rows["sites"] if row["id"] == "j1")
    matching = [
        (idx, row["via_lane"])
        for idx, rows in entry["links"].items()
        for row in rows
        if row["to_lane"] == LANE
    ]
    if len(matching) != 1 or not matching[0][1]:
        raise ValueError("managed_entry_connector_unverified")
    geometry = Geometry(
        meta["network_sha256"],
        LANE,
        "eastbound",
        lane.getLength(),
        int(lane.getLength() / 7.5),
        shape,
        "j1",
        tuple(i for i, _ in matching),
        tuple(v for _, v in matching),
        tuple(sorted(loops)),
        baseline,
    )
    return geometry, audit_rows


def geometry_record(geometry):
    return asdict(geometry)
