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
