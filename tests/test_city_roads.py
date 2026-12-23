import pytest

from services.backend.store import ServiceError
from services.city.roads import CityGraph, build, direction, kmh, save
from services.city.trips import CityTrips, fold, light, street_key

ROWS = [
    "Điện Biên Phủ",
    "Nguyễn Văn Lạc",
    "Phan Đăng Lưu",
    "Lê Quang Định",
    "Bạch Đằng",
    "Đinh Bộ Lĩnh",
]
COLS = [
    "Xô Viết Nghệ Tĩnh",
    "Hai Bà Trưng",
    "Võ Thị Sáu",
    "Pasteur",
    "Nguyễn Hữu Cảnh",
    "Ung Văn Khiêm",
]
STEP = 0.003  # about 330 m
CONFIG = {"congested_below": 0.5, "slow_below": 0.75}


def node_id(r, c):
    return 100 * r + c + 1


def overpass():
    """A 6 x 6 street grid in Binh Thanh, shaped like an Overpass answer; row 0 is the
    trunk road (Điện Biên Phủ), the other rows are tertiary streets."""
    elements = []
    for r, name in enumerate(ROWS):
        nodes = [node_id(r, c) for c in range(6)]
        elements.append(
            {
                "type": "way",
                "id": 1000 + r,
                "nodes": nodes,
                "tags": {"highway": "trunk" if r == 0 else "tertiary", "name": name},
            }
        )
    for c, name in enumerate(COLS):
        tags = {"highway": "secondary", "name": name}
        if name == "Pasteur":
            tags["oneway"] = "yes"
        elements.append(
            {
                "type": "way",
                "id": 2000 + c,
                "nodes": [node_id(r, c) for r in range(6)],
                "tags": tags,
            }
        )
    elements.append(
        {"type": "way", "id": 3000, "nodes": [1, 2], "tags": {"highway": "residential"}}
    )
    for r in range(6):
        for c in range(6):
            elements.append(
                {
                    "type": "node",
                    "id": node_id(r, c),
                    "lon": 106.70 + STEP * c,
                    "lat": 10.78 + STEP * r,
                }
            )
    return {"elements": elements}


class Feed:
    def __init__(self, areas, fetched=1_766_000_000.0):
        self.areas, self.fetched = areas, fetched

    def current(self):
        return self.fetched, self.areas


def jam_on_dbp(speed_kmh=3):
    lng, lat = 106.70 + STEP * 4.5, 10.78
    ring = [
        (lng - 0.001, lat - 0.0005),
        (lng + 0.001, lat - 0.0005),
        (lng + 0.001, lat + 0.0005),
        (lng - 0.001, lat + 0.0005),
    ]
    return {
        "area_id": "9",
        "description": "Điện Biên Phủ",
        "time": "17:40",
        "speed_mps": speed_kmh / 3.6,
        "rings": [ring],
    }


@pytest.fixture
def city(tmp_path):
    path = tmp_path / "graph.json.gz"
    save(build(overpass()), path)
    return path


def test_build_splits_ways_at_junctions_and_keeps_one_way_streets(city):
    g = CityGraph.load(city)
    # 6 rows x 5 stretches x 2 directions + 5 two-way columns x 5 x 2 + Pasteur 5 one way
    assert len(g.ids) == 60 + 50 + 5
    assert "2003:0" in g.index and "-2003:0" not in g.index
    assert "-1000:0" in g.index and len(g.sha) == 64
    i = g.index["1000:0"]
    assert g.street(i) == "Điện Biên Phủ" and 320 < g.length[i] < 340
    assert direction({"oneway": "-1"}, "primary") == -1
    assert direction({}, "motorway") == 1 and direction({"junction": "roundabout"}, "primary") == 1
    assert kmh({"maxspeed": "60"}, "primary") == 60 and kmh({}, "trunk_link") == 25


def test_route_avoids_live_jam_and_says_how_much_longer(city):
    trips = CityTrips(city, Feed([jam_on_dbp()]), CONFIG)
    out = trips.plan("1000:0", "2005:2", "motorcycle")
    assert out["status"] == "OK"
    usual = [f"1000:{k}" for k in range(5)] + ["2005:0", "2005:1", "2005:2"]
    assert [r["edge_id"] for r in out["planned"]["edges"]] == usual
    assert out["first_jam"]["edge_id"] == "1000:4" and out["first_jam"]["speed_kmh"] == 3
    alt = out["alternative"]
    assert "1000:4" not in [r["edge_id"] for r in alt["edges"]]
    assert alt["extra_m"] >= 0 and alt["saving_s"] > 200
    assert set(out["geometry"]) >= set(usual) and len(out["geometry"]["1000:0"]) == 2
    west, south, east, north = out["bbox"]
    assert (
        west == 106.7
        and south == 10.78
        and east == 106.715
        and north > 10.78
        and alt["diverge_index"] >= 1
    )


def test_no_jam_means_no_detour_and_snapshot_says_so(city):
    trips = CityTrips(city, Feed([]), CONFIG)
    out = trips.plan("1000:0", "1000:4", "motorcycle")
    assert out["first_jam"] is None and out["alternative"] is None
    snap = trips.snapshot()
    assert snap["portal_status"] == "NO_JAM_IN_CITY" and snap["suggested_trip"] is None
    assert snap["graph"]["edges"] == 115


def test_snapshot_suggests_a_trip_into_the_jam(city):
    trips = CityTrips(city, Feed([jam_on_dbp()]), CONFIG)
    snap = trips.snapshot()
    assert snap["portal_status"] == "JAM_IN_CITY" and snap["areas"][0]["edges"] == 2
    trip = snap["suggested_trip"]
    assert trip and street_key(trip["o_name"]) != street_key(trip["d_name"])
    plan = trips.plan(trip["o"], trip["d"], "motorcycle")
    assert plan["first_jam"] and plan["alternative"]
    assert trips.snapshot()["suggested_trip"] == trip  # worked out once per portal reading


def test_map_places_and_errors(city):
    trips = CityTrips(city, Feed([jam_on_dbp()]), CONFIG)
    m = trips.map(106.699, 10.779, 106.716, 10.795)
    assert len(m["features"]) == 115
    assert m["features"] and m["edge_states"] == {"1000:4": "CONGESTED", "-1000:4": "CONGESTED"}
    names = [p["name"] for p in trips.places(q="dien bien")["places"]]
    assert names == ["Điện Biên Phủ"]
    near = trips.places(lng=106.7015, lat=10.7801)["places"][0]
    assert near["name"] == "Điện Biên Phủ"
    with pytest.raises(ServiceError):
        trips.map(106.0, 10.0, 107.0, 10.7)
    with pytest.raises(ServiceError):
        trips.plan("1000:0", "9999:0", "motorcycle")
    missing = CityTrips(city.parent / "none.json.gz", Feed([]), CONFIG)
    with pytest.raises(ServiceError) as exc:
        missing.snapshot()
    assert exc.value.code == "CITY_GRAPH_UNAVAILABLE"


def test_text_folding():
    assert fold("Đường Điện Biên Phủ") == "duong dien bien phu"
    assert street_key("Hẻm 142 Đường Ngô Tất Tố") == street_key("Ngô Tất Tố")


def test_map_keeps_the_bigger_roads_when_the_box_is_crowded(city, monkeypatch):
    import services.city.trips as module

    monkeypatch.setattr(module, "MAP_EDGES", 30)
    trips = CityTrips(city, Feed([]), CONFIG)
    m = trips.map(106.699, 10.779, 106.716, 10.795)
    names = {f["properties"]["name"] for f in m["features"]}
    assert m["truncated"] and len(m["features"]) == 30
    assert "Điện Biên Phủ" in names and not names & set(ROWS[1:])  # tertiary rows dropped


def test_light_lines_keep_ends_and_round():
    line = [[106.7 + k * 1e-4, 10.8] for k in range(20)]
    out = light(line)
    assert len(out) == 8 and out[0] == [106.7, 10.8] and out[-1] == [round(106.7 + 19e-4, 5), 10.8]
    assert light([[106.1234567, 10.7654321]]) == [[106.12346, 10.76543]]
