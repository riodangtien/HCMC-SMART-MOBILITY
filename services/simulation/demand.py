"""Build a reproducible fictional demand schedule on connected, class-legal SUMO routes."""

import json
import re
from collections import Counter
from itertools import groupby
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
import sumolib

from scripts.prepare_network import sha256
from scripts.run_smoke import ROOT, write_json
from scripts.validate_network import validate_route

VEHICLES_PATH = ROOT / "simulation/configs/vehicle-types.json"
PROFILES_PATH = ROOT / "simulation/configs/demand-profiles.json"
STATION = (106.71554, 10.79613)
CORRIDORS = {
    "Điện Biên Phủ",
    "Nguyễn Hữu Cảnh",
    "Nguyễn Văn Thương",
    "Xô Viết Nghệ Tĩnh",
    "Nguyễn Gia Trí",
}
STEP_S = 1
TYPES = ("motorcycle", "car", "bus", "ambulance")
CLASS_BY_TYPE = dict(zip(TYPES, ("motorcycle", "passenger", "bus", "emergency"), strict=True))


def allocate(size: int, weights: list[float]) -> list[int]:
    if size < len(weights) or not weights or any(w <= 0 for w in weights):
        raise ValueError("Provide positive weights and at least one trip per class.")
    quotas = np.asarray(weights, dtype=float)
    if not np.isfinite(quotas).all():
        raise ValueError("Weights must be finite.")
    quotas = size * (quotas / quotas.sum())
    counts = np.maximum(1, np.floor(quotas)).astype(int)
    while counts.sum() > size:
        candidates = np.where(counts > 1, counts - quotas, -np.inf)
        counts[int(candidates.argmax())] -= 1
    while counts.sum() < size:
        counts[int((quotas - counts).argmax())] += 1
    return counts.tolist()


def load_inputs() -> tuple[dict, dict]:
    vehicles = json.loads(VEHICLES_PATH.read_text(encoding="utf-8-sig"))["types"]
    demand = json.loads(PROFILES_PATH.read_text(encoding="utf-8-sig"))
    if set(vehicles) != set(TYPES):
        raise ValueError("The vehicle definition must describe all four classes.")
    for kind, data in vehicles.items():
        if data["vClass"] != CLASS_BY_TYPE[kind]:
            raise ValueError(f"Vehicle class mismatch for {kind}.")
        valid = ("length", "width", "maxSpeed", "accel", "decel", "minGap", "tau")
        if any(not np.isfinite(data[key]) or data[key] <= 0 for key in valid):
            raise ValueError(f"Vehicle {kind} requires positive, finite physical parameters.")
        if data["tau"] < STEP_S:
            raise ValueError(f"Vehicle {kind} tau must be at least the simulation step.")
    return vehicles, demand


def endpoint_pool(net, vehicle_class: str) -> list:
    choices = sorted(
        (
            edge
            for edge in net.getEdges()
            if edge.getName() in CORRIDORS
            and edge.getLength() >= 35
            and edge.allows(vehicle_class)
            and edge.getAllowedOutgoing(vehicle_class)
        ),
        key=lambda edge: edge.getID(),
    )
    if len(choices) < 10:
        choices = sorted(
            (
                edge
                for edge in net.getEdges()
                if edge.getLength() >= 35
                and edge.allows(vehicle_class)
                and edge.getAllowedOutgoing(vehicle_class)
            ),
            key=lambda edge: edge.getID(),
        )
    if not choices:
        raise ValueError(f"No endpoint candidates for {vehicle_class}.")
    indices = np.linspace(0, len(choices) - 1, min(46, len(choices)), dtype=int)
    return [choices[index] for index in indices]


def source_way(edge) -> str:
    match = re.match(r"^-?(\d+)(?:$|[#.])", edge.getID())
    return match.group(1) if match else edge.getID()


def respects_guard(path, guards: list[dict]) -> bool:
    compact = [way for way, _ in groupby(source_way(edge) for edge in path)]
    for guard in guards:
        start, end = guard["from_way"], guard["to_way"]
        node = guard["via_node"]
        if node:
            if any(
                source_way(a) == start and source_way(b) == end and a.getToNode().getID() == node
                for a, b in zip(path, path[1:], strict=False)
            ):
                return False
        else:
            forbidden = [start, *guard["via_ways"], end]
            size = len(forbidden)
            if any(compact[i : i + size] == forbidden for i in range(len(compact) - size + 1)):
                return False
    return True


def generate_paths(
    net, vehicle_class: str, generator: np.random.Generator, bias: str, guards: list[dict]
) -> list:
    endpoints = endpoint_pool(net, vehicle_class)
    station_x, station_y = net.convertLonLat2XY(*STATION)
    routes = {}

    def distance(point):
        return float(np.hypot(point[0] - station_x, point[1] - station_y))

    for _ in range(800):
        start, end = generator.choice(len(endpoints), 2, replace=False)
        first, last = endpoints[start], endpoints[end]
        shift = distance(last.getToNode().getCoord()) - distance(first.getFromNode().getCoord())
        if (bias == "toward_station" and shift > -30) or (
            bias == "away_from_station" and shift < 30
        ):
            continue
        edges, _ = net.getShortestPath(first, last, vClass=vehicle_class, reversalPenalty=90)
        if not edges or len(edges) < 3:
            continue
        length = sum(edge.getLength() for edge in edges)
        identifiers = tuple(edge.getID() for edge in edges)
        if (
            400 <= length <= 3500
            and len(set(identifiers)) == len(identifiers)
            and respects_guard(edges, guards)
        ):
            validate_route(net, list(identifiers), vehicle_class)
            routes[identifiers] = edges
        if len(routes) >= 30:
            break
    if len(routes) < 6:
        raise ValueError(f"Only {len(routes)} legal routes found for {vehicle_class}/{bias}.")
    return list(routes.values())


def write_demand(network: Path, out: Path, profile: str, trips: int, seed: int) -> dict:
    vehicles, config = load_inputs()
    if not 0 <= seed <= 2_147_483_647:
        raise ValueError("Seed must be a nonnegative signed 32-bit integer.")
    if profile not in config["profiles"] or not 4 <= trips <= 10_000:
        raise ValueError("Choose a configured demand profile and 4–10000 trips.")
    settings = config["profiles"][profile]
    net = sumolib.net.readNet(str(network))
    guards_file = network.parent / "route-guards.json"
    guards = json.loads(guards_file.read_text(encoding="utf-8"))["restrictions"]
    generator = np.random.default_rng(seed)
    counts = dict(
        zip(
            TYPES,
            allocate(trips, [config["default_vehicle_weights"][v] for v in TYPES]),
            strict=True,
        )
    )
    root = ET.Element("routes")
    for kind in TYPES:
        attrs = {key: str(value) for key, value in vehicles[kind].items()}
        ET.SubElement(root, "vType", {"id": kind, "sigma": "0.5", **attrs})
    pools = {}
    stops = {}
    for kind in TYPES:
        paths = generate_paths(
            net, vehicles[kind]["vClass"], generator, settings["od_direction_bias"], guards
        )
        ids = []
        for index, path in enumerate(paths):
            route_id = f"{kind}-{index:02d}"
            ET.SubElement(
                root, "route", {"id": route_id, "edges": " ".join(edge.getID() for edge in path)}
            )
            ids.append(route_id)
            if kind == "bus":
                for edge in path[1:-1]:
                    eligible = [
                        lane
                        for lane in edge.getLanes()
                        if lane.allows("bus") and lane.getLength() >= 70
                    ]
                    if eligible:
                        lane = eligible[0]
                        stops[route_id] = (lane.getID(), min(40, lane.getLength() - 20))
                        break
        pools[kind] = ids

    mix = np.asarray(settings["interval_weights"], dtype=float)
    if len(mix) != 4 or min(mix) <= 0 or settings["horizon_s"] <= 0:
        raise ValueError("The profile requires four positive interval weights and a horizon.")
    buckets = generator.choice(4, size=trips, p=mix / mix.sum())
    times = (buckets + generator.random(trips)) * settings["horizon_s"] / 4
    kinds = np.repeat(list(TYPES), list(counts.values()))
    generator.shuffle(kinds)
    stop_count = 0
    for index, entry in enumerate(np.argsort(times, kind="stable")):
        kind = kinds[entry]
        route_id = str(generator.choice(pools[kind]))
        vehicle = ET.SubElement(
            root,
            "vehicle",
            {
                "id": f"veh-{index:05d}",
                "type": kind,
                "route": route_id,
                "depart": f"{times[entry]:.2f}",
                "departLane": "best",
            },
        )
        if route_id in stops:
            lane, end_position = stops[route_id]
            ET.SubElement(
                vehicle,
                "stop",
                {
                    "lane": lane,
                    "endPos": f"{end_position:.2f}",
                    "duration": "20",
                },
            )
            stop_count += 1
    ET.indent(root)
    routes = out / "demand.rou.xml"
    ET.ElementTree(root).write(routes, encoding="utf-8", xml_declaration=True)
    data = {
        "data_class": "synthetic",
        "profile": profile,
        "seed": seed,
        "trips": trips,
        "vehicles_by_type": counts,
        "settings": settings,
        "trips_by_departure_quarter": dict(Counter(int(bucket) for bucket in buckets)),
        "route_pool_size": {kind: len(pool) for kind, pool in pools.items()},
        "scheduled_synthetic_bus_stops": stop_count,
        "bus_dwell_assumed_s": 20,
        "source_config_sha256": {p.name: sha256(p) for p in (VEHICLES_PATH, PROFILES_PATH)},
        "demand_sha256": sha256(routes),
        "rng": "numpy PCG64",
        "route_guards_sha256": sha256(guards_file),
    }
    write_json(out / "demand.json", data)
    return data
