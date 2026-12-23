"""Trips across Ho Chi Minh City on the main-road graph, with the portal's live jam areas.

Same idea as services/backend/tripsim.py, at city scale and without SUMO: the usual route is
the fastest on empty roads; the live route uses the jam speeds the public traffic portal of
Sở Xây dựng publishes (services/backend/jams.py: memory only, never stored). When the portal
shows no jam, the city view says so and the Van Thanh SUMO view stays the demonstration.
"""

import threading
import unicodedata
from pathlib import Path

from services.backend import jams
from services.backend.store import ServiceError
from services.city.roads import CityGraph
from services.unified.classification import speed_label

MIN_SAVING_S = 30
MIN_SAVING_SHARE = 0.10
MAP_EDGES = 3500
CLASS_ORDER = ("motorway", "trunk", "primary", "secondary", "tertiary")


def fold(text):
    """Lower case without Vietnamese diacritics, for search ("dien bien phu")."""
    text = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return "".join(c for c in text if unicodedata.category(c) != "Mn")


def street_key(name):
    words = fold(name).split()
    while words and words[0] in ("duong", "hem"):
        words = words[1:]
        while words and any(ch.isdigit() for ch in words[0]):
            words = words[1:]
    return " ".join(words)


def light(coords, keep=8):
    """A box view for a phone: 5 decimals (about 1 m) and at most `keep` points a line."""
    if len(coords) > keep:
        step = (len(coords) - 1) / (keep - 1)
        coords = [coords[round(k * step)] for k in range(keep)]
    return [[round(x, 5), round(y, 5)] for x, y in coords]


class CityTrips:
    def __init__(self, path, feed, config):
        self.path, self.feed, self.config = Path(path), feed, config
        self.lock = threading.Lock()
        self.graph = None
        self.cached = {}  # fetched_utc_s -> (speeds, areas_on_city, suggestion)

    def g(self):
        with self.lock:
            if self.graph is None:
                if not self.path.is_file():
                    raise ServiceError("CITY_GRAPH_UNAVAILABLE", 503)
                self.graph = CityGraph.load(self.path)
            return self.graph

    def state(self, i, speeds):
        g = self.g()
        speed = speeds.get(i)
        if speed is None:
            return "CLEAR", None
        return speed_label(speed, g.free_kmh[i] / 3.6, self.config), speed

    def jams_now(self):
        """(fetched_utc_s, {edge index: speed}, [area summaries]) from the portal."""
        fetched, found = self.feed.current()
        if fetched in self.cached:
            return fetched, *self.cached[fetched][:2]
        g = self.g()
        speeds, touching = {}, []
        for area in found:
            hit = []
            for ring in area["rings"]:
                xs, ys = [p[0] for p in ring], [p[1] for p in ring]
                for i in g.in_box(min(xs), min(ys), max(xs), max(ys), limit=20000):
                    if jams.inside(g.mid(i), ring):
                        hit.append(i)
            if not hit:
                continue
            touching.append(
                {k: area[k] for k in ("area_id", "description", "time")}
                | {
                    "edges": len(hit),
                    "speed_kmh": None
                    if area["speed_mps"] is None
                    else round(area["speed_mps"] * 3.6, 1),
                    "center": [
                        round(sum(g.mid(i)[0] for i in hit) / len(hit), 6),
                        round(sum(g.mid(i)[1] for i in hit) / len(hit), 6),
                    ],
                }
            )
            if area["speed_mps"] is not None:
                for i in hit:
                    speeds[i] = min(speeds.get(i, area["speed_mps"]), area["speed_mps"])
        self.cached = {fetched: (speeds, touching, None)}
        return fetched, speeds, touching

    def describe(self, path, vehicle, speeds):
        g = self.g()
        rows = []
        for i in path:
            label, speed = self.state(i, speeds)
            rows.append(
                {
                    "edge_id": g.ids[i],
                    "name": g.street(i),
                    "length_m": round(g.length[i], 1),
                    "seconds": round(g.seconds(i, vehicle, speeds), 1),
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

    def edge(self, edge_id):
        g = self.g()
        if edge_id not in g.index:
            raise ServiceError("CITY_EDGE_NOT_FOUND", 422)
        return g.index[edge_id]

    def plan_idx(self, o, d, vehicle, speeds):
        g = self.g()
        usual = g.route(o, d, vehicle)
        if usual is None:
            return {"status": "NO_ROUTE"}
        best = g.route(o, d, vehicle, speeds) if speeds else usual
        planned = self.describe(usual, vehicle, speeds)
        rows = planned["edges"]
        jam = next(
            (
                {"index": k, **row, "from_start_m": round(sum(x["length_m"] for x in rows[:k]), 1)}
                for k, row in enumerate(rows)
                if row["state"] == "CONGESTED"
            ),
            None,
        )
        out = {"status": "OK", "planned": planned, "first_jam": jam, "alternative": None}
        if best and best != usual:
            alt = self.describe(best, vehicle, speeds)
            saving = planned["eta_s"] - alt["eta_s"]
            if saving >= MIN_SAVING_S and saving >= MIN_SAVING_SHARE * planned["eta_s"]:
                split = next(
                    (k for k, (a, b) in enumerate(zip(usual, best, strict=False)) if a != b),
                    min(len(usual), len(best)),
                )
                out["alternative"] = alt | {
                    "saving_s": round(saving, 1),
                    "extra_m": round(alt["distance_m"] - planned["distance_m"], 1),
                    "diverge_index": split,
                }
        return out

    def plan(self, o, d, vehicle):
        fetched, speeds, _ = self.jams_now()
        out = self.plan_idx(self.edge(o), self.edge(d), vehicle, speeds)
        out["fetched_utc_s"] = int(fetched)
        if out["status"] == "OK":
            g = self.g()
            rows = out["planned"]["edges"] + (out["alternative"] or {}).get("edges", [])
            pts = [g.nodes[n] for r in rows for n in g.path[g.index[r["edge_id"]]]]
            # the route's own lines, so the map can draw it even when the box view is cut short
            out["geometry"] = {r["edge_id"]: g.coords(g.index[r["edge_id"]]) for r in rows}
            out["bbox"] = [
                min(p[0] for p in pts),
                min(p[1] for p in pts),
                max(p[0] for p in pts),
                max(p[1] for p in pts),
            ]
        return out

    def suggest(self, speeds, vehicle="motorcycle", tries=16):
        """A trip whose usual route runs into the worst live jam and that a longer road beats."""
        cached = next(iter(self.cached.values()), None)
        if cached and cached[2] is not None:
            return cached[2] or None
        g = self.g()
        worst = sorted(
            (s / (g.free_kmh[i] / 3.6), i)
            for i, s in speeds.items()
            if self.state(i, speeds)[0] == "CONGESTED" and g.street(i)
        )
        best, used, seen_jams = None, 0, set()
        for _, jam in worst:
            key = street_key(g.street(jam))
            if key in seen_jams:
                continue
            seen_jams.add(key)
            ahead = g.reach(jam, "out", 2500)

            def along(start, links, limit_m=2000, key=key):
                """Follow the jam's street away from it, as far as limit_m."""
                chain, here, dist = [], start, 0.0
                seen = {start}
                while dist < limit_m:
                    ends = g.into[g.path[here][0]] if links == "into" else g.out[g.path[here][-1]]
                    nxt = [
                        j
                        for j in ends
                        if j not in seen
                        and street_key(g.street(j)) == key
                        and g.ids[j].lstrip("-") != g.ids[here].lstrip("-")
                    ]
                    if not nxt:
                        break
                    here = nxt[0]
                    seen.add(here)
                    dist += g.length[here]
                    chain.append((dist, here))
                return chain

            def pick(dist, key=key, jam=jam):
                # just past the jam: its own street onwards, then the nearest stretch of each
                # street leaving it (near the jam the usual route still runs through it)
                same = [i for d, i in along(jam, "out") if d >= 300][:2]
                by_street = {}
                for i, d in dist.items():
                    k = street_key(g.street(i))
                    if 300 <= d <= 2500 and k and k != key and i not in speeds:
                        by_street[k] = min(by_street.get(k, (d, i)), (d, i))
                return same + [i for _, i in sorted(by_street.values())[:4]]

            back = [i for d, i in along(jam, "into") if d >= 600][-3:][::-1]

            for o in back:
                for d in pick(ahead):
                    if used >= tries:
                        break
                    if street_key(g.street(o)) == street_key(g.street(d)):
                        continue
                    used += 1
                    trip = self.plan_idx(o, d, vehicle, speeds)
                    alt = trip.get("alternative")
                    if trip["status"] == "OK" and alt and trip["first_jam"]:
                        score = alt["saving_s"] + trip["planned"]["distance_m"] / 50
                        if best is None or score > best[2]:
                            best = o, d, score
            if used >= tries or len(seen_jams) >= 4:
                break
        found = (
            {
                "o": g.ids[best[0]],
                "d": g.ids[best[1]],
                "v": vehicle,
                "o_name": g.street(best[0]),
                "d_name": g.street(best[1]),
            }
            if best
            else {}
        )
        for k, v in self.cached.items():
            self.cached[k] = (v[0], v[1], found)
        return found or None

    def snapshot(self):
        g = self.g()
        try:
            fetched, speeds, touching = self.jams_now()
        except ServiceError as exc:
            return {"source": "OBSERVED_PUBLIC_PORTAL", "portal_status": exc.code, "areas": []}
        jammed = [i for i in speeds if self.state(i, speeds)[0] == "CONGESTED"]
        return {
            "source": "OBSERVED_PUBLIC_PORTAL",
            "data_class": "OBSERVED",
            "attribution": jams.SOURCE,
            "fetched_utc_s": int(fetched),
            "portal_status": "JAM_IN_CITY" if jammed else "NO_JAM_IN_CITY",
            "areas": touching,
            "congested_edges": len(jammed),
            "graph": {
                "edges": len(g.ids),
                "sha256": g.sha,
                "attribution": "© OpenStreetMap contributors",
            },
            "suggested_trip": self.suggest(speeds) if jammed else None,
            "note": "Đường lớn toàn TP.HCM từ OpenStreetMap (không gồm hẻm). Kẹt xe là bản đồ "
            "kẹt xe thật của Sở Xây dựng, chỉ đọc, không lưu. Người đi là kịch bản; thời gian "
            "đường thoáng là giả định tốc độ, chưa hiệu chỉnh.",
        }

    def map(self, west, south, east, north):
        g = self.g()
        if not (0 < east - west <= 0.6 and 0 < north - south <= 0.6):
            raise ServiceError("CITY_MAP_BOX_TOO_LARGE", 422)
        try:
            _, speeds, _ = self.jams_now()
        except ServiceError:
            speeds = {}
        found = g.in_box(west, south, east, north, limit=10**7)
        truncated = len(found) > MAP_EDGES
        if truncated:
            # too many for a phone: keep the bigger roads everywhere rather than cut a corner
            found = sorted(found, key=lambda i: (g.cls[i] % len(CLASS_ORDER), g.cls[i]))[:MAP_EDGES]
        states = {}
        for i in found:
            label, _ = self.state(i, speeds)
            if label != "CLEAR":
                states[g.ids[i]] = label
        return {
            "features": [
                {
                    "type": "Feature",
                    "id": g.ids[i],
                    "properties": {"edge_id": g.ids[i], "name": g.street(i)},
                    "geometry": {"type": "LineString", "coordinates": light(g.coords(i))},
                }
                for i in found
            ],
            "edge_states": states,
            "truncated": truncated,
        }

    def places(self, q=None, lng=None, lat=None):
        g = self.g()
        if lng is not None and lat is not None:
            i = g.nearest((lng, lat))
            if i is None:
                raise ServiceError("CITY_POINT_OUTSIDE", 422)
            return {"places": [{"id": g.ids[i], "name": g.street(i) or "Đường không tên"}]}
        needle = fold(q or "").strip()
        if len(needle) < 2:
            return {"places": []}
        groups = {}
        for i, n in enumerate(g.name):
            name = g.names[n]
            if name and needle in fold(name):
                groups.setdefault(name, []).append(i)
        out = []
        for name in sorted(groups, key=lambda s: (not fold(s).startswith(needle), len(s)))[:20]:
            edges = groups[name]
            cx = sum(g.mid(i)[0] for i in edges) / len(edges)
            cy = sum(g.mid(i)[1] for i in edges) / len(edges)
            mid = min(edges, key=lambda i: (g.mid(i)[0] - cx) ** 2 + (g.mid(i)[1] - cy) ** 2)
            out.append({"id": g.ids[mid], "name": name, "edges": len(edges)})
        return {"places": out}
