"""Phase 05C end-to-end: the real backend serves the UI, a browser drives the Citizen App
incident flow and the Dashboard D3 operator panel. Skips when Playwright or a browser is absent."""

import os
import socket
import threading
import time
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
sync_api = pytest.importorskip("playwright.sync_api")
uvicorn = pytest.importorskip("uvicorn")

from services.backend.app import create_app  # noqa: E402
from services.backend.config import Settings  # noqa: E402


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
def server(tmp_path):
    port = free_port()
    config = uvicorn.Config(
        create_app(Settings(data=tmp_path, port=port)),
        host="127.0.0.1",
        port=port,
        log_level="error",
    )
    srv = uvicorn.Server(config)
    thread = threading.Thread(target=srv.run, daemon=True)
    thread.start()
    for _ in range(100):
        if srv.started:
            break
        time.sleep(0.05)
    yield f"http://127.0.0.1:{port}"
    srv.should_exit = True
    thread.join(5)


def launch(p):
    candidates = [{}]
    for path in (os.environ.get("HCMC_E2E_CHROMIUM"), "/opt/pw-browsers/chromium"):
        if path and Path(path).exists():
            candidates.insert(0, {"executable_path": path})
    candidates.append({"channel": "msedge"})
    for options in candidates:
        try:
            return p.chromium.launch(**options)
        except Exception:  # noqa: BLE001 - try the next local browser
            continue
    pytest.skip("No Chromium/Edge available for Playwright")


def visible(page):
    return page.eval_on_selector_all(".device-wrap", "w => w.filter(x => !x.hidden).map(x => x.id)")


def test_citizen_incident_reaches_dashboard(server):
    with sync_api.sync_playwright() as p:
        browser = launch(p)
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        errors = []
        app = ctx.new_page()
        app.on("pageerror", lambda e: errors.append(str(e)))
        app.goto(server + "/ui/citizen-app/app.html")
        app.wait_for_selector("#live-state:not([hidden])")
        assert visible(app) == ["c1"]

        # a resident creates a real account (the mock session button is gone when live)
        assert not app.is_visible("#c1 .screen-body > button.demo")
        app.wait_for_selector("#acc-user")
        app.fill("#acc-user", "nguoi.dan")
        app.fill("#acc-pass", "mat-khau-an-toan")
        app.click("#acc-new")
        app.wait_for_function("!document.getElementById('c2').hidden")
        app.click('#c2 a.shortcut[href="#c10"]')
        app.wait_for_function("!document.getElementById('c10').hidden")
        app.wait_for_function("!document.getElementById('c10-send').disabled")
        assert visible(app) == ["c10"]

        app.click('#c10 .type[data-cat="flooding"]')
        app.fill("#c10-note", "gọi 0912345678")
        app.click("#c10-send")
        app.wait_for_function(
            "document.getElementById('c10-why').textContent.includes('số điện thoại')"
        )
        app.fill("#c10-note", "Ngập sâu trước hầm")
        app.click("#c10-send")
        app.wait_for_function("document.getElementById('c10-why').textContent.startsWith('Đã gửi')")
        app.wait_for_selector("#c10 .reports li")

        dash = ctx.new_page()
        dash.on("pageerror", lambda e: errors.append(str(e)))
        dash.set_viewport_size({"width": 1600, "height": 900})
        dash.goto(server + "/ui/dashboard/#d3")
        dash.wait_for_selector('#incidents button[data-status="ACKNOWLEDGED"]')
        assert "Ngập sâu trước hầm" in dash.text_content("#incidents")
        dash.click('#incidents button[data-status="ACKNOWLEDGED"]')
        dash.wait_for_function(
            "document.getElementById('incidents').textContent.includes('Đã tiếp nhận')"
        )

        app.click("#c10 .back")
        app.click('#c2 .tabbar a[href="#c8"]')
        app.click('#c8 .more a[href="#c10"]')
        app.wait_for_function(
            "document.querySelector('#c10 .reports')?.textContent.includes('Đã tiếp nhận')"
        )
        assert app.evaluate("document.documentElement.scrollWidth") <= 390
        assert errors == []
        browser.close()


def test_twin_page_loads_without_errors(server):
    with sync_api.sync_playwright() as p:
        browser = launch(p)
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(server + "/ui/twin/")
        page.wait_for_function("document.getElementById('overlay').textContent.includes('bản ghi')")
        assert "Chưa có bản ghi" in page.text_content("#overlay") or page.is_visible("#scene")
        assert errors == []
        browser.close()


def test_citizen_trip_through_jam_offers_detour(server):
    """C11 on a tiny stand-in network: the planner is the real Trip code, the network
    and snapshot endpoints are stubbed because the registered net is not in every checkout."""
    from tests.test_trip_sim import trip

    sim = trip({"b": 1.0})
    plan = sim.plan("o", "d", "motorcycle")
    coords = {
        "o": [[106.700, 10.800], [106.701, 10.800]],
        "a": [[106.701, 10.800], [106.702, 10.800]],
        "b": [[106.702, 10.800], [106.704, 10.800]],
        "d": [[106.704, 10.800], [106.705, 10.800]],
        "c1": [[106.702, 10.800], [106.703, 10.802]],
        "c2": [[106.703, 10.802], [106.704, 10.800]],
    }
    geo = {
        "network_sha256": "sha-test",
        "features": [
            {
                "id": e,
                "properties": {"edge_id": e, "name": "Đường " + e},
                "geometry": {"type": "LineString", "coordinates": c},
            }
            for e, c in coords.items()
        ],
    }
    snapshot = {
        "source": "SIMULATED_SUMO",
        "run_id": "run-test",
        "as_of_s": 27600,
        "congested_edges": 1,
        "edge_states": {"b": "CONGESTED"},
        "portal_status": "NO_JAM_ON_NETWORK",
        "note": "Đường thật, người đi là kịch bản.",
        "suggested_trip": {"o": "alley", "d": "d", "v": "motorcycle", "o_name": "Hẻm 1"},
    }
    import json as _json

    def fulfil(body):
        return lambda route: route.fulfill(
            status=200, content_type="application/json", body=_json.dumps(body)
        )

    with sync_api.sync_playwright() as p:
        browser = launch(p)
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        ctx.add_init_script("window.HCMC_RIDE_S = 2")
        ctx.route("**/v1/networks/van-thanh-v2/map*", fulfil(geo))
        ctx.route("**/v1/trip-sim/snapshot*", fulfil(snapshot))
        ctx.route("**/v1/trip-sim", fulfil(plan | {"snapshot": snapshot}))
        errors = []
        app = ctx.new_page()
        app.on("pageerror", lambda e: errors.append(str(e)))
        app.goto(server + "/ui/citizen-app/app.html#c11")
        app.wait_for_selector("#c11-go")
        assert "MÔ PHỎNG" in app.text_content("#c11 .live-card")
        assert "không có vùng kẹt" in app.text_content("#c11 .live-card")
        assert app.input_value("#c11-o") == "alley" and app.input_value("#c11-d") == "d"
        app.click("#c11-go")
        app.wait_for_selector("#c11-alert:not([hidden])")
        text = app.text_content("#c11-alert")
        assert "Đường b" in text and "dài hơn 0,2 km" in text and "3,6 km/h" in text
        app.click("#c11-yes")
        app.wait_for_function(
            "document.getElementById('c11-out').textContent.startsWith('Đã đến nơi')",
            timeout=15000,
        )
        assert "Nếu giữ đường cũ" in app.text_content("#c11-out")
        assert app.text_content("#c11-street") == "Đường d · đã đến"
        assert app.evaluate("document.documentElement.scrollWidth") <= 390
        assert errors == []
        browser.close()


def test_citizen_city_trip_uses_live_jams(server, tmp_path):
    """C11 city view: the real CityTrips code on a small street grid with one live jam area;
    the endpoints are stubbed so the test needs neither the city graph nor the portal."""
    import json as _json

    from services.city.roads import build, save
    from services.city.trips import CityTrips  # noqa: I001
    from tests.test_city_roads import CONFIG, Feed, jam_on_dbp, overpass

    path = tmp_path / "graph.json.gz"
    save(build(overpass()), path)
    trips = CityTrips(path, Feed([jam_on_dbp()]), CONFIG)
    snap = trips.snapshot() | {"attribution": "Sở Xây dựng TP.HCM"}
    pick = snap["suggested_trip"]
    plan = trips.plan(pick["o"], pick["d"], "motorcycle")
    w, s, e, n = plan["bbox"]
    box = trips.map(w - 0.003, s - 0.003, e + 0.003, n + 0.003)

    def fulfil(body):
        return lambda route: route.fulfill(
            status=200, content_type="application/json", body=_json.dumps(body)
        )

    with sync_api.sync_playwright() as p:
        browser = launch(p)
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        ctx.add_init_script("window.HCMC_RIDE_S = 2")
        ctx.route("**/v1/city/snapshot*", fulfil(snap))
        ctx.route("**/v1/city/trip", fulfil(plan))
        ctx.route("**/v1/city/map*", fulfil(box))
        ctx.route("**/v1/city/places*", fulfil(trips.places(q="dien")))
        errors = []
        app = ctx.new_page()
        app.on("pageerror", lambda e: errors.append(str(e)))
        app.goto(server + "/ui/citizen-app/app.html#c11")
        app.wait_for_selector("#c11-go")
        assert app.get_attribute("#c11-city", "aria-pressed") == "true"
        assert "1 vùng kẹt" in app.text_content("#c11 .live-card")
        assert app.input_value("#c11-o") == pick["o_name"]
        app.click("#c11-go")
        app.wait_for_selector("#c11-alert:not([hidden])")
        assert "Điện Biên Phủ" in app.text_content("#c11-alert")
        app.click("#c11-yes")
        app.wait_for_function(
            "document.getElementById('c11-out').textContent.startsWith('Đã đến nơi')",
            timeout=15000,
        )
        # typing a street name finds it in the city graph
        app.fill("#c11-o", "dien")
        app.wait_for_function(
            "document.querySelectorAll('#c11-o-list option').length > 0", timeout=5000
        )
        app.click("#c11-vt")
        app.click("#c11-city")  # before the Van Thanh view has loaded: the city view must win
        app.wait_for_timeout(1500)
        assert "vùng kẹt" in app.text_content("#c11-body")
        assert app.get_attribute("#c11-city", "aria-pressed") == "true"
        assert app.evaluate("document.documentElement.scrollWidth") <= 390
        assert errors == []
        browser.close()
