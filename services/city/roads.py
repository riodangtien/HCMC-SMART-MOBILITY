"""Main roads of Ho Chi Minh City as a directed graph, built from an OpenStreetMap extract.

Source: OpenStreetMap via Overpass (ODbL 1.0, © OpenStreetMap contributors), the ways tagged
highway=motorway|trunk|primary|secondary|tertiary (and their _link roads) inside the city's
administrative boundary. Alleys and residential streets are left out so the graph fits a
desktop machine; the Van Thanh SUMO network keeps them for its own area.

Edges are the stretches of a way between two junctions, one per direction of travel
(oneway=yes / -1, motorways and roundabouts are one way). Free-flow speeds are the posted
maxspeed when tagged, else the class defaults below: an empty-road assumption, so travel
times built from them are a lower bound, never a calibrated estimate.
"""

import gzip
import hashlib
import heapq
import json
import math
from pathlib import Path

CLASSES = ("motorway", "trunk", "primary", "secondary", "tertiary")
# km/h on an empty road when maxspeed is not tagged (assumption, see module docstring)
DEFAULT_KMH = {"motorway": 70, "trunk": 50, "primary": 40, "secondary": 35, "tertiary": 30}
LINK_KMH = 25
VEHICLE_KMH = {"motorcycle": 50, "car": 70, "bus": 50}
OVERPASS_QUERY = """[out:json][timeout:600];
area["boundary"="administrative"]["admin_level"="4"]["name"="Thành phố Hồ Chí Minh"]->.city;
way["highway"~"^(motorway|trunk|primary|secondary|tertiary)(_link)?$"](area.city);
out body;
>;
out skel qt;
"""
GRID = 0.01  # degrees, about 1.1 km: cell size of the spatial index


def haversine(a, b):
    lng1, lat1, lng2, lat2 = map(math.radians, (*a, *b))
    h = (
        math.sin((lat2 - lat1) / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin((lng2 - lng1) / 2) ** 2
    )
    return 2 * 6371000 * math.asin(math.sqrt(h))


def kmh(tags, cls):
    raw = str(tags.get("maxspeed", "")).split(";")[0].strip()
    if raw.isdigit() and 5 <= int(raw) <= 120:
        return int(raw)
    base = cls.removesuffix("_link")
    return LINK_KMH if cls.endswith("_link") else DEFAULT_KMH.get(base, 30)


def direction(tags, cls):
    """+1 forward only, -1 backward only, 0 both ways."""
    oneway = str(tags.get("oneway", "")).lower()
    if oneway in ("yes", "true", "1"):
        return 1
    if oneway == "-1":
        return -1
    if oneway == "no":
        return 0
    return (
        1 if cls.startswith("motorway") or tags.get("junction") in ("roundabout", "circular") else 0
    )


def build(raw):
    """Overpass JSON (ways with node ids, then the nodes) -> compact graph dict."""
    coords, ways = {}, []
    for el in raw.get("elements", ()):
        if el.get("type") == "node" and "lat" in el:
            coords[el["id"]] = (round(el["lon"], 6), round(el["lat"], 6))
        elif el.get("type") == "way":
            cls = str(el.get("tags", {}).get("highway", ""))
            if cls.removesuffix("_link") in CLASSES and len(el.get("nodes", ())) >= 2:
                ways.append(el)
    uses = {}
    for w in ways:
        for i, n in enumerate(w["nodes"]):
            uses[n] = uses.get(n, 0) + (2 if i in (0, len(w["nodes"]) - 1) else 1)
    index, nodes = {}, []

    def node(osm):
        if osm not in index:
            index[osm] = len(nodes)
            nodes.append(coords[osm])
        return index[osm]

    names, classes, edges = [""], list(CLASSES) + [c + "_link" for c in CLASSES], []
    name_id = {"": 0}
    for w in sorted(ways, key=lambda w: w["id"]):
        tags = w.get("tags", {})
        cls = tags["highway"]
        name = str(tags.get("name") or tags.get("ref") or "")
        if name not in name_id:
            name_id[name] = len(names)
            names.append(name)
        pts = [n for n in w["nodes"] if n in coords]
        cuts = [0] + [i for i in range(1, len(pts) - 1) if uses.get(pts[i], 0) > 1] + [len(pts) - 1]
        way = direction(tags, cls)
        for k, (a, b) in enumerate(zip(cuts, cuts[1:], strict=False)):
            run = [node(n) for n in pts[a : b + 1]]
            length = sum(haversine(nodes[p], nodes[q]) for p, q in zip(run, run[1:], strict=False))
            if length <= 0:
                continue
            speed = kmh(tags, cls)
            row = [name_id[name], classes.index(cls), round(length, 1), speed]
            if way >= 0:
                edges.append([f"{w['id']}:{k}", *row, run])
            if way <= 0:
                edges.append([f"-{w['id']}:{k}", *row, run[::-1]])
    return {
        "schema": "hcmc-city-roads-v1",
        "classes": classes,
        "names": names,
        "nodes": nodes,
        # [edge_id, name index, class index, length_m, free_kmh, [node indexes along it]]
        "edges": edges,
    }


def save(graph, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(graph, ensure_ascii=False, separators=(",", ":")).encode()
    with gzip.GzipFile(path, "wb", mtime=0) as f:
        f.write(data)
    return hashlib.sha256(path.read_bytes()).hexdigest()


class CityGraph:
    """Loaded graph with a router and a coarse spatial index."""

    def __init__(self, data, sha=""):
        self.sha = sha
        self.names, self.classes, self.nodes = data["names"], data["classes"], data["nodes"]
        self.ids, self.name, self.cls, self.length, self.free_kmh, self.path = (
            [],
            [],
            [],
            [],
            [],
            [],
        )
        for edge_id, name, cls, length, speed, run in data["edges"]:
            self.ids.append(edge_id)
            self.name.append(name)
            self.cls.append(cls)
            self.length.append(float(length))
            self.free_kmh.append(float(speed))
            self.path.append(run)
        self.index = {e: i for i, e in enumerate(self.ids)}
        self.out = [[] for _ in self.nodes]  # node -> edges leaving it
        self.into = [[] for _ in self.nodes]
        for i, run in enumerate(self.path):
            self.out[run[0]].append(i)
            self.into[run[-1]].append(i)
        self.grid = {}
        for i in range(len(self.ids)):
            self.grid.setdefault(self.cell(self.mid(i)), []).append(i)

    @classmethod
    def load(cls, path):
        raw = Path(path).read_bytes()
        return cls(json.loads(gzip.decompress(raw)), hashlib.sha256(raw).hexdigest())

    @staticmethod
    def cell(p):
        return int(p[0] // GRID), int(p[1] // GRID)

    def mid(self, i):
        run = self.path[i]
        a, b = self.nodes[run[(len(run) - 1) // 2]], self.nodes[run[len(run) // 2]]
        return (a[0] + b[0]) / 2, (a[1] + b[1]) / 2

    def street(self, i):
        return self.names[self.name[i]]

    def coords(self, i):
        return [list(self.nodes[n]) for n in self.path[i]]

    def near(self, point, rings=1):
        cx, cy = self.cell(point)
        for dx in range(-rings, rings + 1):
            for dy in range(-rings, rings + 1):
                yield from self.grid.get((cx + dx, cy + dy), ())

    def nearest(self, point):
        best = min(self.near(point, 2), key=lambda i: haversine(point, self.mid(i)), default=None)
        return best

    def in_box(self, west, south, east, north, limit=6000):
        out = []
        for x in range(int(west // GRID), int(east // GRID) + 1):
            for y in range(int(south // GRID), int(north // GRID) + 1):
                for i in self.grid.get((x, y), ()):
                    lng, lat = self.mid(i)
                    if west <= lng <= east and south <= lat <= north:
                        out.append(i)
                        if len(out) >= limit:
                            return out
        return out

    def seconds(self, i, vehicle, speeds=None):
        free = min(self.free_kmh[i], VEHICLE_KMH[vehicle]) / 3.6
        now = (speeds or {}).get(i)
        speed = free if now is None else max(0.5, min(now, free))
        return self.length[i] / speed

    def route(self, start, end, vehicle, speeds=None, max_settled=400000):
        """Fastest edge path from edge `start` to edge `end` (both included), A* on edges."""
        if start == end:
            return [start]
        target = self.nodes[self.path[end][0]]
        top = VEHICLE_KMH[vehicle] / 3.6

        def h(i):
            return haversine(self.nodes[self.path[i][-1]], target) / top

        cost = {start: self.seconds(start, vehicle, speeds)}
        prev = {start: None}
        heap = [(cost[start] + h(start), start)]
        settled = 0
        while heap:
            _, i = heapq.heappop(heap)
            if i == end:
                path = []
                while i is not None:
                    path.append(i)
                    i = prev[i]
                return path[::-1]
            settled += 1
            if settled > max_settled:
                return None
            base = cost[i]
            for j in self.out[self.path[i][-1]]:
                if self.ids[j].lstrip("-") == self.ids[i].lstrip("-"):
                    continue  # no U-turn straight back along the same stretch
                c = base + self.seconds(j, vehicle, speeds)
                if c < cost.get(j, math.inf):
                    cost[j] = c
                    prev[j] = i
                    heapq.heappush(heap, (c + h(j), j))
        return None

    def reach(self, start, links, limit_m):
        """Edges reachable from `start` along `links` ("out" forward, "into" backward), with
        the road distance to them, up to limit_m."""
        dist, heap = {start: 0.0}, [(0.0, start)]
        while heap:
            d, i = heapq.heappop(heap)
            if d > dist.get(i, math.inf) or d > limit_m:
                continue
            ends = self.out[self.path[i][-1]] if links == "out" else self.into[self.path[i][0]]
            for j in ends:
                if self.ids[j].lstrip("-") == self.ids[i].lstrip("-"):
                    continue  # the same stretch the other way: a U-turn
                nd = d + self.length[j]
                if nd < dist.get(j, math.inf):
                    dist[j] = nd
                    heapq.heappush(heap, (nd, j))
        return dist
