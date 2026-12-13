"""Build a separate synthetic diamond, including a signal on the short route."""

import json
import random
import subprocess
from xml.etree import ElementTree as ET

from scripts.prepare_network import sha256
from scripts.run_phase03e0 import xml
from scripts.run_smoke import sumo_binary, write_json
from services.simulation.demand import load_inputs


def build(path):
    path.mkdir(parents=True)
    nodes, edges, turns = (ET.Element(name) for name in ("nodes", "edges", "connections"))
    for name, x, y in (
        ("start", -310, 0),
        ("fork", 0, 0),
        ("short", 180, 0),
        ("long", 180, 155),
        ("merge", 360, 0),
        ("end", 540, 0),
        ("south", 180, -135),
        ("north", 180, 135),
    ):
        ET.SubElement(
            nodes,
            "node",
            id=name,
            x=str(x),
            y=str(y),
            type="traffic_light" if name == "short" else "priority",
        )
    definitions = (
        ("origin", "start", "fork"),
        ("short-in", "fork", "short"),
        ("short-out", "short", "merge"),
        ("long-in", "fork", "long"),
        ("long-out", "long", "merge"),
        ("exit", "merge", "end"),
        ("cross-in", "south", "short"),
        ("cross-out", "short", "north"),
    )
    for key, start, end in definitions:
        ET.SubElement(edges, "edge", {"id": key, "from": start, "to": end, "speed": "13.89"})
    choices = {
        "short": ("origin", "short-in", "short-out", "exit"),
        "long": ("origin", "long-in", "long-out", "exit"),
        "cross": ("cross-in", "cross-out"),
    }
    for route in choices.values():
        for a, b in zip(route, route[1:], strict=False):
            ET.SubElement(turns, "connection", {"from": a, "to": b, "fromLane": "0", "toLane": "0"})
    for name, node in (("nodes", nodes), ("edges", edges), ("connections", turns)):
        xml(path / f"{name}.xml", node)
    build = subprocess.run(
        [
            sumo_binary("netconvert"),
            "-n",
            "nodes.xml",
            "-e",
            "edges.xml",
            "-x",
            "connections.xml",
            "--no-turnarounds",
            "true",
            "-o",
            "generated.net.xml",
        ],
        cwd=path,
        capture_output=True,
        text=True,
        timeout=30,
    )
    (path / "netconvert.log").write_text(build.stdout + build.stderr, encoding="utf-8")
    build.check_returncode()
    original = path / "generated.net.xml"
    network = ET.parse(original).getroot()
    signal = network.find("tlLogic")
    link = next(
        int(c.attrib["linkIndex"])
        for c in network.findall("connection")
        if c.get("from") == "short-in" and c.get("tl") == "short"
    )
    width = len(signal.find("phase").attrib["state"])
    if width != 2:
        raise ValueError("Expected two explicit protected streams.")
    signal[:] = []
    for chosen, green in ((link, 13), (1 - link, 30)):
        state = "".join("G" if i == chosen else "r" for i in range(width))
        ET.SubElement(signal, "phase", state=state, duration=str(green))
        ET.SubElement(signal, "phase", state=state.replace("G", "y"), duration="3")
        ET.SubElement(signal, "phase", state="rr", duration="2")
    xml(path / "network.net.xml", network)
    xml(path / "detectors.add.xml", ET.Element("additional"))
    write_json(path / "route-guards.json", {"restrictions": []})
    write_json(path / "routes.json", choices)
    write_json(
        path / "provenance.json",
        {
            "version": "route-choice-fixture-v1",
            "data_quality": "SYNTHETIC",
            "network_sha256": sha256(path / "network.net.xml"),
            "ancestor_sha256": sha256(original),
            "signal": "native fixed in all arms, 13 s green short, 30 s crossing; 3 s yellow, 2 s all red",
            "change": "synthetic signal plan only compared with generated ancestor",
            "historical_network_modified": False,
        },
    )


def demand(path, destination, load, seed):
    rng = random.Random(seed)
    root = ET.Element("routes")
    vehicles, _ = load_inputs()
    for kind, attrs in vehicles.items():
        ET.SubElement(
            root, "vType", {"id": kind, "sigma": "0.5", **{k: str(v) for k, v in attrs.items()}}
        )
    choices = json.loads((path / "routes.json").read_text(encoding="utf-8"))
    for name, edges in choices.items():
        ET.SubElement(root, "route", id=name, edges=" ".join(edges))
    trips = []
    for i in range(load):
        initial = ["motorcycle", "car", "bus", "ambulance"]
        kind = initial[i] if i < len(initial) else rng.choices(initial, weights=[68, 25, 6, 1])[0]
        route = "cross" if i >= 4 and rng.random() < 0.25 else "short"
        depart = round(rng.uniform(0, 470), 2)
        trips.append((depart, i, kind, route))
    for depart, i, kind, route in sorted(trips):
        ET.SubElement(
            root,
            "vehicle",
            id=f"v{i:05}",
            type=kind,
            route=route,
            depart=f"{depart:.2f}",
            departLane="best",
        )
    xml(destination / "demand.rou.xml", root)
