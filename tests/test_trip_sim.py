import heapq
import json

import pytest

from services.backend.jams import JamFeed, areas, inside, match, rings
from services.backend.store import ServiceError
from services.backend.tripsim import Trip, street, worst_minute

CONFIG = {"congested_below": 0.5, "slow_below": 0.75}
POLICY = {"ttl_s": 60, "stopped_penalty_s": 45, "max_detour": 1.8}
LIMITS = {"motorcycle": 20.0, "car": 30.0, "bus": 20.0}


class Graph:
    """o -> a -> b -> d is short; o -> a -> c1 -> c2 -> d is 200 m longer."""

    version, sha = "van-thanh-v2", "sha-test"

    def __init__(self):
        self.length = {"o": 100.0, "a": 100.0, "b": 200.0, "d": 100.0, "c1": 200.0, "c2": 200.0}
        self.speed = dict.fromkeys(self.length, 13.9)
        self.edges = dict.fromkeys(self.length)
        self.next = {"o": ["a"], "a": ["b", "c1"], "b": ["d"], "c1": ["c2"], "c2": ["d"]}
        self.legal = {cls: set(self.length) for cls in ("motorcycle", "passenger", "bus")}
        self.moves = {cls: (self.next, {}) for cls in self.legal}

    def candidates(self, start, end, cls, costs, *, closed=frozenset(), lane=None, k=5):
        found, heap = [], [(costs[start], [start])]
        while heap and len(found) < k:
            cost, path = heapq.heappop(heap)
            if path[-1] == end:
                found.append(tuple(path))
                continue
            for nxt in self.next.get(path[-1], ()):
                if nxt not in path and nxt not in closed:
                    heapq.heappush(heap, (cost + costs[nxt], [*path, nxt]))
        return found


def trip(speeds):
    snap = {"source": "SIMULATED_SUMO", "as_of_s": 27600, "speeds": speeds}
    return Trip(Graph(), LIMITS, POLICY, CONFIG, snap, lambda e: "Đường " + e)


def test_jam_ahead_offers_longer_faster_road():
    out = trip({"b": 1.0}).plan("o", "d", "motorcycle")
    assert out["status"] == "OK"
    assert [r["edge_id"] for r in out["planned"]["edges"]] == ["o", "a", "b", "d"]
    jam = out["first_jam"]
    assert jam["edge_id"] == "b" and jam["index"] == 2 and jam["from_start_m"] == 200
    assert jam["speed_kmh"] == 3.6 and jam["name"] == "Đường b"
    alt = out["alternative"]
    assert [r["edge_id"] for r in alt["edges"]] == ["o", "a", "c1", "c2", "d"]
    assert alt["extra_m"] == 200 and alt["saving_s"] > 100 and alt["diverge_index"] == 2
    assert alt["eta_s"] < out["planned"]["eta_s"]


def test_no_alternative_when_jam_is_mild_or_absent():
    clear = trip({}).plan("o", "d", "motorcycle")
    assert clear["first_jam"] is None and clear["alternative"] is None
    slow = trip({"b": 10.0}).plan("o", "d", "motorcycle")  # ratio 0.72: SLOW, not a jam
    assert slow["first_jam"] is None and slow["alternative"] is None
    assert slow["planned"]["edges"][2]["state"] == "SLOW"


def test_suggest_finds_a_trip_across_the_jam():
    t = trip({"b": 1.0})
    assert t.suggest() is None  # the tiny graph has nothing 4-9 edges from the jam
    assert t.suggest(lo=1, hi=3) == {
        "o": "o",
        "d": "d",
        "v": "motorcycle",
        "o_name": "Đường o",
        "d_name": "Đường d",
    }
    assert trip({}).suggest(lo=1, hi=3) is None


def test_worst_minute_counts_congested_edges():
    g = Graph()
    rows = [
        {"time_s": 60, "speeds": {"b": 10.0}},
        {"time_s": 120, "speeds": {"b": 1.0, "c1": 2.0, "zz": 0.1}},
        {"time_s": 180, "speeds": {"b": 1.0}},
    ]
    time_s, speeds, count = worst_minute(rows, g, CONFIG)
    assert (time_s, count) == (120, 2) and "zz" not in speeds


SQUARE = [[106.71, 10.80], [106.72, 10.80], [106.72, 10.81], [106.71, 10.81], [106.71, 10.80]]


def portal_answer(items):
    return json.dumps({"value": [json.dumps(i) for i in items]}) + ";/*"


def test_portal_areas_are_parsed_and_matched_to_edges():
    raw = portal_answer(
        [
            {
                "ID": 7,
                "AreaDesc": "Điện Biên Phủ",
                "Speed": 8,
                "Shape": {"Shape": {"type": "Polygon", "coordinates": [SQUARE]}},
                "Radius": 0,
                "Time": "17:30",
            },
            {"ID": 8, "Speed": 5, "Shape": "not a shape"},
        ]
    )
    found = areas(raw)
    assert len(found) == 1 and found[0]["speed_mps"] == pytest.approx(8 / 3.6)
    speeds, touching = match(found, {"in": (106.715, 10.805), "out": (106.73, 10.805)})
    assert speeds == {"in": pytest.approx(8 / 3.6)}
    assert touching == [
        {"area_id": "7", "description": "Điện Biên Phủ", "time": "17:30", "edges": 1}
    ]


def test_rings_accept_lat_lng_order_and_strings():
    flipped = [[b, a] for a, b in SQUARE]
    assert rings(json.dumps({"type": "Polygon", "coordinates": [flipped]}))[0][0] == (106.71, 10.80)
    assert inside((106.715, 10.805), rings({"coordinates": [SQUARE]})[0])
    assert areas('{"value":[]}') == []


def test_feed_errors_back_off_and_disabled_feed_refuses():
    with pytest.raises(ServiceError) as off:
        JamFeed(enabled=False).current()
    assert off.value.code == "JAM_FEED_DISABLED"

    class Down:
        calls = 0

        def request(self, *args, **kwargs):
            Down.calls += 1
            raise OSError("no route")

    feed = JamFeed(http=Down())
    with pytest.raises(ServiceError) as first:
        feed.current()
    assert first.value.code == "JAM_FEED_UNREACHABLE:OSError"
    with pytest.raises(ServiceError) as second:
        feed.current()
    assert second.value.code == "JAM_FEED_BACKOFF" and Down.calls == 1


def test_street_names_are_compared_without_prefixes():
    assert street("Đường Ngô Tất Tố") == street("Ngô Tất Tố") == street("Hẻm 142 Ngô Tất Tố")
    assert street("Hẻm 219/3A Đường Ngô Tất Tố") == "ngô tất tố"
    assert street("Điện Biên Phủ") != street("Ngô Tất Tố")
