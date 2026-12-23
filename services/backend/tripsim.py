"""A resident's trip through congestion: the road ahead is jammed, is a longer road better?

The roads, their lengths, speed limits, turn rules and street names are the registered
Van Thanh V2 network (built from OpenStreetMap). Only the congestion comes from a
snapshot, and the snapshot says where it came from:

- OBSERVED_PUBLIC_PORTAL: jam areas published by the public traffic portal of Sở Xây dựng
  TP.HCM, matched to network edges (see services/backend/jams.py), never stored;
- SIMULATED_SUMO: the most congested recorded minute of a completed SUMO run, used when
  the portal has no jam on this network.

The resident's movement along the route is a scenario played by the app; the times are
the sum of edge travel times at the snapshot's speeds, so they are an estimate under that
snapshot, not a calibrated prediction.
"""

import json
import math
import re
import threading
from collections import deque
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from services.backend import jams
from services.backend.domain import OSM_SOURCE, osm_names, way_id
from services.backend.store import ServiceError
from services.routing.engine import Observation, Query, RouteEngine
from services.simulation.demand import CLASS_BY_TYPE
from services.unified.classification import speed_label

# an alternative is offered only when it saves both this much time and this share
MIN_SAVING_S = 30
MIN_SAVING_SHARE = 0.10
MINUTES = "observation-minutes.jsonl"
VN = timezone(timedelta(hours=7))


def street(name):
    """The street a name belongs to: "Đường Ngô Tất Tố" and "Hẻm 142 Ngô Tất Tố" are
    both Ngô Tất Tố."""
    name, prefix = name.strip().lower(), re.compile(r"^(đường|hẻm\s+[\d/]+\w*)\s+")
    while prefix.match(name):
        name = prefix.sub("", name, count=1)
    return re.sub(r"\s+", " ", name)


def edge_state(graph, edge, speeds, config):
    speed = speeds.get(edge)
    if speed is None:
        return "CLEAR", None
    label = speed_label(speed, graph.speed[edge], config)
    return label, speed


def worst_minute(rows, graph, config):
    """Pick the recorded minute with the most congested edges (earliest on ties)."""
    best = None
    for row in rows:
        speeds = {
            e: float(v)
            for e, v in (row.get("speeds") or {}).items()
            if e in graph.edges and isinstance(v, (int, float)) and math.isfinite(v) and v >= 0
        }
        jams = sum(edge_state(graph, e, speeds, config)[0] == "CONGESTED" for e in speeds)
        if best is None or jams > best[2]:
            best = int(row["time_s"]), speeds, jams
    return best


def read_minutes(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


class Trip:
    """Routes on one congestion snapshot; one engine so edge costs are computed once."""

    def __init__(self, graph, limits, policy, config, snapshot, names=None):
        self.graph, self.config, self.policy = graph, config, policy
        self.snapshot = snapshot
        self.names = names or (lambda edge: "")
        self.as_of = int(snapshot["as_of_s"])
        self.speeds = snapshot["speeds"]
        self.engine = RouteEngine(graph, limits, policy)
        self.observed = Observation(self.as_of, graph.sha, self.speeds)

    def query(self, o, d, v):
        return Query(
            "tripsim",
            o,
            d,
            self.as_of,
            v,
            "R1",
            self.graph.version,
            self.graph.sha,
            None,
            None,
            ("road",),
            self.policy["max_detour"],
            "PROVISIONAL",
        )

    def describe(self, edges, details):
        rows = []
        for e in edges:
            label, speed = edge_state(self.graph, e, self.speeds, self.config)
            rows.append(
                {
                    "edge_id": e,
                    "name": self.names(e),
                    "length_m": round(self.graph.length[e], 1),
                    "seconds": round(details[e].seconds, 1),
                    "state": label,
                    "speed_kmh": None if speed is None else round(speed * 3.6, 1),
                }
            )
        return {
            "edges": rows,
            "distance_m": round(sum(r["length_m"] for r in rows), 1),
            "eta_s": round(sum(r["seconds"] for r in rows), 1),
            "congested_m": round(sum(r["length_m"] for r in rows if r["state"] == "CONGESTED"), 1),
        }

    def plan(self, o, d, v):
        base = self.query(o, d, v)
        planned = self.engine.recommend(base, k=1)
        if planned["status"] != "OK" or not planned["routes"]:
            return {"status": "NO_ROUTE"}
        usual = next(r for r in planned["routes"] if r["route_id"] == planned["selected_route_id"])[
            "edges"
        ]
        live = replace(base, policy="R2", snapshot_s=self.as_of)
        details, _ = self.engine.costs(live, self.observed)
        result = self.engine.recommend(live, self.observed, k=3)
        best_id = result["options"]["fastest"]["route_id"]
        best = next(r for r in result["routes"] if r["route_id"] == best_id)["edges"]
        planned_view = self.describe(usual, details)
        rows = planned_view["edges"]
        jam = next(
            (
                {"index": i, **row, "from_start_m": round(sum(x["length_m"] for x in rows[:i]), 1)}
                for i, row in enumerate(rows)
                if row["state"] == "CONGESTED"
            ),
            None,
        )
        out = {"status": "OK", "planned": planned_view, "first_jam": jam, "alternative": None}
        if best != usual:
            alt = self.describe(best, details)
            saving = planned_view["eta_s"] - alt["eta_s"]
            if saving >= MIN_SAVING_S and saving >= MIN_SAVING_SHARE * planned_view["eta_s"]:
                # where the new route leaves the usual one: the resident can still turn there
                split = next(
                    (i for i, (a, b) in enumerate(zip(usual, best, strict=False)) if a != b),
                    min(len(usual), len(best)),
                )
                out["alternative"] = alt | {
                    "saving_s": round(saving, 1),
                    "extra_m": round(alt["distance_m"] - planned_view["distance_m"], 1),
                    "diverge_index": split,
                }
        return out

    def suggestion(self):
        """suggest(), worked out once per snapshot."""
        if not hasattr(self, "_suggested"):
            self._suggested = self.suggest()
        return self._suggested

    def suggest(self, v="motorcycle", tries=48, lo=5, hi=30):
        """An origin and destination whose usual route crosses the worst jam and that a
        longer road beats: the scenario the app plays when the resident picks none."""
        graph = self.graph
        cls = CLASS_BY_TYPE[v]
        forward = graph.moves[cls][0]
        backward = {}
        for a, outs in forward.items():
            for b in outs:
                backward.setdefault(b, []).append(a)
        jams = sorted(
            (
                (speed / graph.speed[e], e)
                for e, speed in self.speeds.items()
                if e in graph.legal[cls]
                and edge_state(graph, e, self.speeds, self.config)[0] == "CONGESTED"
            ),
        )

        alley = lambda e: self.names(e).startswith("Hẻm")  # noqa: E731

        def ring(start, links):
            seen, queue, found = {start}, deque([(start, 0)]), {}
            while queue:
                edge, depth = queue.popleft()
                name = self.names(edge)
                if lo <= depth <= hi and name:
                    found[name] = edge, depth  # one edge per street, the farthest one
                if depth < hi:
                    for nxt in links.get(edge, ()):
                        if nxt not in seen:
                            seen.add(nxt)
                            queue.append((nxt, depth + 1))
            # main streets, then the farther ones: a longer trip on known streets reads better
            order = sorted(found.values(), key=lambda x: (alley(x[0]), -x[1]))
            return [e for e, _ in order[:6]]

        best, used = None, 0
        for _, jam in jams[:6]:
            for o in ring(jam, backward):
                for d in ring(jam, forward):
                    if used >= tries:
                        break
                    if street(self.names(o)) == street(self.names(d)):
                        continue
                    used += 1
                    try:
                        trip = self.plan(o, d, v)
                    except ValueError:
                        continue
                    alt = trip.get("alternative")
                    if trip["status"] == "OK" and alt and trip["first_jam"]:
                        new = alt["edges"][alt["diverge_index"] :]
                        score = (
                            alt["saving_s"]
                            + trip["planned"]["eta_s"] / 10
                            - 20 * sum(r["name"].startswith("Hẻm") for r in new)
                            - 30 * (alley(o) + alley(d))
                            # a trip of a kilometre or more is easier to follow on the map
                            + 60 * min(1.0, trip["planned"]["distance_m"] / 1000)
                        )
                        if best is None or score > best[2]:
                            best = o, d, score
        if best is None:
            return None
        return {
            "o": best[0],
            "d": best[1],
            "v": v,
            "o_name": self.names(best[0]),
            "d_name": self.names(best[1]),
        }


class TripService:
    """Chooses the congestion snapshot (portal first, recorded SUMO minute otherwise) and
    keeps one Trip per snapshot."""

    def __init__(self, domain, store, evidence, feed, network="van-thanh-v2"):
        self.domain, self.store, self.evidence, self.feed = domain, store, evidence, feed
        self.network = network
        self.minutes = {}  # run_id -> (time_s, speeds, jams) or None
        self.trips = {}
        self.lock = threading.Lock()

    def context(self):
        folder, sha = self.domain.bundle(self.network)
        graph = self.domain.graph(folder, sha)
        return graph, sha

    def names(self):
        table = osm_names(str(OSM_SOURCE))
        return lambda edge: table.get(way_id(edge), "")

    def midpoints(self, sha):
        geo = self.domain.geometry(self.network, sha, "edges", "wgs84")
        out = {}
        for f in geo["features"]:
            line = f["geometry"]["coordinates"]
            a, b = line[(len(line) - 1) // 2], line[len(line) // 2]
            out[f["properties"]["edge_id"]] = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        return out

    def portal(self, graph, sha):
        fetched, found = self.feed.current()
        speeds, touching = jams.match(found, self.midpoints(sha))
        speeds = {e: v for e, v in speeds.items() if e in graph.edges}
        local = datetime.fromtimestamp(fetched, VN)
        return {
            "source": "OBSERVED_PUBLIC_PORTAL",
            "data_class": "OBSERVED",
            "attribution": jams.SOURCE,
            "fetched_utc_s": int(fetched),
            "as_of_s": local.hour * 3600 + local.minute * 60 + local.second,
            "areas_total": len(found),
            "areas_on_network": touching,
            "speeds": speeds,
        }

    def recorded(self, graph, config):
        best = None
        for row in self.store.list(200):
            rid = row["run_id"]
            if row["state"] != "COMPLETED" or row["network_id"] != self.network:
                continue
            if rid not in self.minutes:
                self.minutes[rid] = None
                try:
                    run = self.evidence.checked(rid)[0]
                except ServiceError:
                    continue
                path = next(
                    (p for p in (run / "raw" / MINUTES, run / MINUTES) if p.is_file()), None
                )
                if path:
                    self.minutes[rid] = worst_minute(read_minutes(path), graph, config)
            got = self.minutes[rid]
            if got and got[2] and (best is None or got[2] > best[1][2]):
                best = rid, got, row["scenario_id"]
        if best is None:
            raise ServiceError("NO_RECORDED_CONGESTION", 404)
        rid, (time_s, speeds, count), scenario = best
        return {
            "source": "SIMULATED_SUMO",
            "data_class": "SIMULATED",
            "attribution": "SUMO, mạng Văn Thánh V2, lượt " + rid,
            "run_id": rid,
            "scenario_id": scenario,
            "as_of_s": time_s,
            "congested_edges": count,
            "speeds": speeds,
        }

    def snapshot(self, source="auto"):
        graph, sha = self.context()
        config = self.domain.plan["classification"]
        portal_status = None
        snap = None
        if source in ("auto", "portal"):
            try:
                snap = self.portal(graph, sha)
                jammed = any(
                    edge_state(graph, e, snap["speeds"], config)[0] == "CONGESTED"
                    for e in snap["speeds"]
                )
                portal_status = "JAM_ON_NETWORK" if jammed else "NO_JAM_ON_NETWORK"
                if not jammed and source == "auto":
                    snap = None
            except ServiceError as exc:
                if source == "portal":
                    raise
                portal_status = exc.code
        if snap is None:
            snap = self.recorded(graph, config)
        snap["portal_status"] = portal_status
        key = (snap["source"], snap.get("run_id"), snap.get("fetched_utc_s"), snap["as_of_s"])
        with self.lock:
            if key not in self.trips:
                if len(self.trips) > 8:
                    self.trips.clear()
                self.trips[key] = Trip(
                    graph,
                    self.domain.vehicle_limits,
                    self.domain.route_plan["policy"],
                    config,
                    snap,
                    self.names(),
                )
            return self.trips[key]

    @staticmethod
    def public(trip):
        snap = trip.snapshot
        states = {}
        for e in snap["speeds"]:
            label, _ = edge_state(trip.graph, e, snap["speeds"], trip.config)
            if label != "CLEAR":
                states[e] = label
        return {k: v for k, v in snap.items() if k != "speeds"} | {
            "network_sha256": trip.graph.sha,
            "edge_states": states,
            "note": "Đường, tên đường và luật rẽ là thật (OpenStreetMap). Người đi là kịch bản; "
            "thời gian là ước tính theo tốc độ của ảnh chụp kẹt xe này, chưa hiệu chỉnh.",
        }
