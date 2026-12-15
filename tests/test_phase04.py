import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from fastapi.testclient import TestClient  # noqa: E402

from services.backend.app import create_app  # noqa: E402
from services.backend.config import Settings  # noqa: E402
from services.backend.domain import Domain  # noqa: E402
from services.backend.dto import ForecastInput  # noqa: E402
from services.backend.evidence import Evidence, page_events  # noqa: E402
from services.backend.fs import Lease, child  # noqa: E402
from services.backend.identity import Identity  # noqa: E402
from services.backend.jobs import Jobs  # noqa: E402
from services.backend.quality import quality_eta  # noqa: E402
from services.backend.store import ServiceError, Store  # noqa: E402
from services.unified.common import V2_NETWORK, sha256, write  # noqa: E402
from services.unified.contracts import EventStore  # noqa: E402


@pytest.fixture
def store(tmp_path):
    db = Store(tmp_path / "test.sqlite")
    db.migrate()
    return db


def payload(**kwargs):
    return {
        "scenario_id": "S0",
        "network_id": "van-thanh-v2",
        "load": "low",
        "seed": 95321,
        "forecast": "off",
        "streaming": True,
        "model_version": None,
        **kwargs,
    }


def test_schema_migration_and_reopen(store):
    store.migrate()
    with store.connect() as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 3
        assert db.execute("PRAGMA journal_mode").fetchone()[0].lower() == "wal"
    assert store.list() == []


def test_phase04_database_upgrades_in_place(tmp_path):
    from services.unified.common import ROOT

    db = Store(tmp_path / "old.sqlite")
    with db.connect() as con:
        con.executescript((ROOT / "database/phase04-v1.sql").read_text(encoding="utf-8"))
        con.execute("PRAGMA user_version=1")
        con.execute("INSERT INTO mock_sessions VALUES('h','synthetic-old',9e12)")
    db.migrate()
    with db.connect() as con:
        assert con.execute("PRAGMA user_version").fetchone()[0] == 3
        assert con.execute("SELECT alias FROM mock_sessions").fetchone()[0] == "synthetic-old"
        assert con.execute("SELECT count(*) FROM mock_incidents").fetchone()[0] == 0


def test_migration_rejects_future_version(store):
    with store.connect() as db:
        db.execute("PRAGMA user_version=99")
    with pytest.raises(ServiceError, match="DATABASE_SCHEMA_INCOMPATIBLE"):
        store.migrate()


def test_corrupt_database_fails_readiness(tmp_path):
    p = tmp_path / "db.sqlite"
    p.write_bytes(b"invalid!" * 400)
    with pytest.raises(sqlite3.DatabaseError):
        Store(p).migrate()


def test_transaction_rolls_back(store):
    with pytest.raises(RuntimeError), store.transaction() as db:
        db.execute(
            "INSERT INTO mock_sessions(token_hash,alias,expires) VALUES ('hash','alias',100)"
        )
        raise RuntimeError("controlled")
    with store.connect() as db:
        assert db.execute("SELECT count(*) FROM mock_sessions").fetchone()[0] == 0


def test_idempotency_under_concurrency(store):
    def submit(_):
        return store.create(payload(), "same-request", 8)

    with ThreadPoolExecutor(max_workers=5) as pool:
        rows = list(pool.map(submit, range(16)))
    assert len({x[0]["run_id"] for x in rows}) == 1
    assert sum(x[1] for x in rows) == 1
    with pytest.raises(ServiceError, match="IDEMPOTENCY_CONFLICT"):
        store.create(payload(seed=12), "same-request", 8)


def test_queue_limit_and_single_claim(store):
    first, _ = store.create(payload(), None, 1)
    with pytest.raises(ServiceError, match="QUEUE_FULL"):
        store.create(payload(), None, 1)
    assert store.claim()["run_id"] == first["run_id"]
    second, _ = store.create(payload(), None, 1)
    assert store.claim() is None
    store.update(first["run_id"], "FAILED", "TEST")
    assert store.claim()["run_id"] == second["run_id"]


def test_queue_cancel_is_terminal(store):
    job, _ = store.create(payload(), None, 1)
    assert store.cancel(job["run_id"])["state"] == "CANCELLED"
    assert store.claim() is None
    with pytest.raises(ServiceError, match="RUN_ALREADY_TERMINAL"):
        store.cancel(job["run_id"])


def test_recovery_preserves_partial_output(tmp_path):
    s = Settings(data=tmp_path)
    s.prepare()
    store = Store(s.db)
    store.migrate()
    job, _ = store.create(payload(), None, 1)
    stale = store.claim()
    run = s.runs / stale["run_id"]
    run.mkdir()
    (run / "partial.json").write_text("{}", encoding="utf-8")
    runtime = Jobs(s, store)
    runtime.start()
    try:
        assert store.run(job["run_id"])["reason"] == "BACKEND_RESTART_INTERRUPTED"
        assert (run / "partial.json").is_file()
        assert runtime.marker(job["run_id"]).exists()
    finally:
        runtime.stop()


def test_exclusive_lease(tmp_path):
    a, b = (Lease(tmp_path / "worker.lock") for _ in range(2))
    assert a.acquire()
    try:
        assert not b.acquire()
    finally:
        a.close()
    assert b.acquire()
    b.close()


@pytest.mark.parametrize(
    ("eta", "cost", "src", "expected"),
    [
        (76682.21295745618, 76682.21295745618, "observed", "ETA_EDGE_HALTING_CENSORED"),
        (0, 0, "observed_stopped_proxy", "ETA_EDGE_STOPPED"),
        (11, 10, "freeflow", "ETA_COST_RECONCILIATION"),
        (100, 100, "freeflow", "ETA_BEYOND_REGISTERED_WINDOW"),
        (10, 10, "freeflow", None),
    ],
)
def test_eta_quality_gate(eta, cost, src, expected):
    graph = SimpleNamespace(length={"1508462064": 80})
    clean, reason = quality_eta(
        {"eta_s": eta, "edge_costs": [{"edge_id": "1508462064", "source": src, "seconds": cost}]},
        graph,
        departure_s=10,
        cutoff_s=100,
    )
    assert reason == expected
    assert clean == (eta if expected is None else None)


@pytest.mark.parametrize(
    "name", ("../private", "foo/../../private", "foo:alternate", "C:\\outside")
)
def test_path_rejects_outside(tmp_path, name):
    with pytest.raises(ServiceError, match="UNSAFE_ARTIFACT_PATH"):
        child(tmp_path, name)


def test_cursor_parity_gap_and_resume(tmp_path):
    p = tmp_path / "journal"
    store = EventStore(p, "r-test", "S0", None, "PROVISIONAL")
    for i in range(6):
        store.emit("simulation_status", {"status": "RUNNING"}, i)
    first, after, offset, gap = page_events(p, 0, 2)
    assert [r["sequence"] for r in first] == [1, 2] and gap is None
    second, _, _, gap = page_events(p, after, 2, offset=offset)
    assert [r["sequence"] for r in second] == [3, 4] and gap is None
    body = p.read_text().splitlines()
    p.write_text("\n".join(body[:2] + body[3:]) + "\n")
    assert page_events(p, 0, 5)[-1] == {"expected": 3, "actual": 4}


def test_partial_event_is_read_after_writer_flush(tmp_path):
    p = tmp_path / "journal"
    p.write_bytes(b'{"sequence":1')
    assert page_events(p, 0, 1) == ([], 0, 0, None)
    with p.open("ab") as f:
        f.write(b',"kind":"simulation_status","payload":{}}\n')
    assert page_events(p, 0, 1)[1] == 1


def test_mock_session_hash_only_and_expiration(store):
    now = [100.0]
    identity = Identity(store, clock=lambda: now[0])
    token, created = identity.create(20)
    assert token not in json.dumps(created)
    identity.access(token, scopes=["schedule", "priority"], ttl=5)
    assert identity.has(token, "schedule")
    now[0] = 106.0
    assert not identity.has(token, "schedule")
    identity.access(token, scopes=["schedule"], ttl=300)
    assert identity.has(token, "schedule")
    assert identity.access(token, revoke=True)["claims"] == []
    assert identity.access(None)["mode"] == "GUEST"
    with store.connect() as conn:
        assert token not in repr([tuple(r) for r in conn.execute("SELECT * FROM mock_sessions")])
    now[0] = 121.0
    with pytest.raises(ServiceError, match="EXPIRED"):
        identity.access(token)
    with store.connect() as conn:
        assert not conn.execute("SELECT * FROM mock_sessions").fetchall()


def test_mock_invalid_token_and_guest_revoke(store):
    identity = Identity(store)
    with pytest.raises(ServiceError, match="INVALID_MOCK_SESSION"):
        identity.access("invalid")
    with pytest.raises(ServiceError, match="MOCK_SESSION_REQUIRED"):
        identity.access(None, revoke=True)


def test_invalid_config_is_rejected(monkeypatch):
    monkeypatch.setenv("HCMC_PORT", "80")
    with pytest.raises(ValueError, match="INVALID_SETTING:PORT"):
        Settings.load()


@pytest.fixture
def api_client(tmp_path):
    app = create_app(Settings(data=tmp_path))
    with TestClient(app, base_url="http://localhost:8000") as client:
        yield client


def test_health_console_swagger_and_privacy_failure(api_client):
    assert api_client.get("/health/live").json()["status"] == "LIVE"
    assert api_client.get("/docs").status_code == 200
    spec = api_client.get("/openapi.json").json()
    assert spec["info"]["version"] == "0.4.0"
    assert "/v1/runs/{run_id}/export" in spec["paths"]
    response = api_client.post("/v1/mock/sessions", json={"phone": "canary-sensitive"})
    assert response.status_code == 422 and "canary-sensitive" not in response.text
    assert api_client.get("/").status_code == 200


def test_product_ui_is_served_same_origin(api_client):
    page = api_client.get("/ui/dashboard/index.html")
    assert page.status_code == 200 and "hcmc-live.js" in page.text
    assert api_client.get("/ui/citizen-app/").status_code == 200
    assert api_client.get("/ui/shared/hcmc-live.js").status_code == 200
    assert "twin.js" in api_client.get("/ui/twin/").text
    assert "home.js" in api_client.get("/ui/").text
    three = api_client.get("/ui/vendor/three/three-twin.js")
    assert three.status_code == 200
    assert three.headers["content-type"].startswith("text/javascript")
    assert api_client.get("/ui/design-system/tokens.css").headers["x-frame-options"] == "DENY"
    assert api_client.get("/ui/../services/backend/config.py").status_code == 404


def test_host_origin_and_request_size(api_client):
    assert api_client.get("/health/live", headers={"Host": "example.test"}).status_code == 400
    assert (
        api_client.get("/v1/catalog", headers={"Origin": "https://outside.test"}).status_code == 403
    )
    assert api_client.post("/v1/runs", content=b"x" * 50_000).status_code == 413


def test_websocket_origin_denied(api_client):
    from starlette.websockets import WebSocketDisconnect

    with (
        pytest.raises(WebSocketDisconnect),
        api_client.websocket_connect(
            "/v1/runs/r-00000000000000000000000000000000/events",
            headers={"Origin": "https://outside.test"},
        ),
    ):
        pytest.fail("unexpected connection")


def test_session_cookies_and_revoke(api_client):
    r = api_client.post("/v1/mock/sessions", json={})
    assert r.status_code == 201 and "HttpOnly" in r.headers["set-cookie"]
    assert "mock-" not in r.text
    assert api_client.post("/v1/mock/consents", json={"scopes": ["schedule"]}).status_code == 200
    assert api_client.post("/v1/mock/consents/revoke").json()["consents"] == []
    assert api_client.post("/v1/mock/session/logout").json()["mode"] == "GUEST"


def test_mock_incident_flow(api_client):
    body = {"category": "flooding", "note": "Ngập"}
    assert api_client.post("/v1/mock/incidents", json=body).status_code == 401
    api_client.post("/v1/mock/sessions", json={})
    for note in ("gọi 0912 345 678", "mail a.b@example.test", "CCCD 012345678901"):
        r = api_client.post("/v1/mock/incidents", json=dict(body, note=note))
        assert r.status_code == 422 and r.json()["error"]["code"] == "PII_NOT_ALLOWED"
    assert api_client.post("/v1/mock/incidents", json=dict(body, category="x")).status_code == 422
    r = api_client.post("/v1/mock/incidents", json=body)
    assert r.status_code == 201
    item = r.json()
    assert item["status"] == "RECEIVED" and item["alias"].startswith("synthetic-")
    assert item["dispatched"] is False and item["data_class"] == "MOCK"
    listed = api_client.get("/v1/mock/incidents?status=RECEIVED").json()
    assert [x["incident_id"] for x in listed["incidents"]] == [item["incident_id"]]
    url = f"/v1/mock/incidents/{item['incident_id']}/status"
    assert api_client.post(url, json={"status": "ACKNOWLEDGED"}).json()["status"] == "ACKNOWLEDGED"
    assert api_client.post(url, json={"status": "DISMISSED"}).status_code == 409
    missing = api_client.post("/v1/mock/incidents/inc-0/status", json={"status": "DISMISSED"})
    assert missing.status_code == 404
    assert api_client.get("/v1/citizen/10").json()["endpoint"] == "/v1/mock/incidents"
    r = api_client.post("/v1/mock/incidents", json=dict(body, edge_id="main_e"))
    assert r.json()["error"]["code"] == "EDGE_REQUIRES_NETWORK"
    r = api_client.post(
        "/v1/mock/incidents", json=dict(body, network_id="van-thanh-v2", edge_id="no_such_edge")
    )
    assert r.json()["error"]["code"] in ("EDGE_NOT_IN_NETWORK", "NETWORK_ARTIFACT_UNAVAILABLE")
    if (V2_NETWORK / "network.net.xml").is_file():
        assert r.status_code == 422


def test_scenario_scope_and_model_gate(api_client):
    r = api_client.post("/v1/runs", json=payload(scenario_id="V2-S3"))
    assert r.json()["error"]["code"] == "SCENARIO_BLOCKED"
    if not (V2_NETWORK / "network.net.xml").is_file():
        pytest.skip("V2 evidence not on this host")
    r = api_client.post(
        "/v1/runs",
        json=payload(scenario_id="S2-ROUTING-PILOT", model_version="0" * 64, forecast="h15"),
    )
    assert r.json()["error"]["code"] == "INVALID_MODEL_VERSION"


def test_forecast_stale_wrong_horizon_and_network(tmp_path):
    if not (V2_NETWORK / "network.net.xml").is_file():
        pytest.skip("V2 evidence not on this host")
    d = Domain(Settings(data=tmp_path))
    raw = {
        "network_id": "van-thanh-v2",
        "network_sha256": d.plan["van_thanh_sha256"],
        "registry_id": d.plan["pinned_forecast_registry"],
        "edge_id": "A",
        "feature_end_s": 60,
        "issued_at_s": 60,
        "as_of_s": 200,
        "target_s": 360,
        "horizon_s": 300,
        "features": {},
    }
    assert d.forecast(ForecastInput(**raw))["reason"] == "STALE_FORECAST"
    assert (
        d.forecast(ForecastInput(**(raw | {"horizon_s": 1800})))["reason"] == "UNSUPPORTED_HORIZON"
    )
    assert (
        d.forecast(ForecastInput(**(raw | {"network_id": "dpla-lab-v1"})))["reason"]
        == "MODEL_OR_NETWORK_MISMATCH"
    )


def test_v2_geometry_roundtrip(tmp_path):
    import sumolib

    if not (V2_NETWORK / "network.net.xml").is_file():
        pytest.skip("V2 evidence not on this host")
    domain = Domain(Settings(data=tmp_path))
    folder, sha = domain.bundle("van-thanh-v2")
    net = sumolib.net.readNet(str(folder / "network.net.xml"))
    record = domain.geometry("van-thanh-v2", sha, "junctions", "wgs84")
    for node in record["features"][::18]:
        lon, lat = node["geometry"]["coordinates"]
        xy = net.convertLonLat2XY(lon, lat)
        actual = net.getNode(node["id"]).getCoord()
        assert xy == pytest.approx(actual, abs=1e-5)
        assert 106.69 < lon < 106.74 and 10.77 < lat < 10.82


def test_missing_replay_is_not_live(tmp_path):
    s = Settings(data=tmp_path)
    s.prepare()
    db = Store(s.db)
    db.migrate()
    row, _ = db.create(payload(), None, 1)
    with pytest.raises(ServiceError, match="REPLAY_ARTIFACT_UNAVAILABLE"):
        Evidence(s, db, Domain(s)).checked(row["run_id"])


def test_unified_replay_checks_its_manifest_after_directory_walk(tmp_path):
    s = Settings(data=tmp_path)
    s.prepare()
    db = Store(s.db)
    db.migrate()
    row, _ = db.create(payload(), None, 1)
    run = s.runs / row["run_id"]
    run.mkdir()
    stream = run / "events.jsonl"
    EventStore(stream, row["run_id"], "S0", None, "PROVISIONAL").emit(
        "kpi_summary", {"completed": 1}, 30
    )
    write(
        run / "unified-manifest.json",
        {
            "schema_version": 1,
            "run_id": row["run_id"],
            "status": "COMPLETED",
            "artifacts": {"events.jsonl": sha256(stream)},
        },
    )
    service = Evidence(s, db, Domain(s))
    replay = service.replay(row["run_id"], 0, 2, None, None, None)
    assert replay["mode"] == "RECORDED REPLAY"
    assert replay["events"][0]["payload"]["completed"] == 1


def test_db_lock_returns_error_and_does_not_create_partial(tmp_path, store):
    path = Path(store.path)
    blocker = sqlite3.connect(path)
    try:
        blocker.execute("BEGIN IMMEDIATE")
        with pytest.raises(sqlite3.OperationalError, match="locked"):
            store.create(payload(), None, 1)
    finally:
        blocker.close()
    assert store.list() == []


def test_run_history_reads_verified_kpi(tmp_path):
    s = Settings(data=tmp_path)
    app = create_app(s)
    with TestClient(app, base_url="http://localhost:8000") as client:
        db = Store(s.db)
        row, _ = db.create(payload(), None, 4)
        missing, _ = db.create(payload(seed=7), None, 4)
        run = s.runs / row["run_id"]
        run.mkdir()
        stream = run / "events.jsonl"
        EventStore(stream, row["run_id"], "S0", None, "PROVISIONAL").emit(
            "kpi_summary", {"completed": 9, "vehicle_delay_s": 12.5}, 30
        )
        write(
            run / "unified-manifest.json",
            {
                "schema_version": 1,
                "run_id": row["run_id"],
                "status": "COMPLETED",
                "artifacts": {"events.jsonl": sha256(stream)},
            },
        )
        with db.transaction() as con:
            con.execute("UPDATE runs SET state='COMPLETED'")
        runs = {r["run_id"]: r for r in client.get("/v1/research/run-history").json()["runs"]}
        assert runs[row["run_id"]]["kpi"]["vehicle_delay_s"] == 12.5
        assert runs[row["run_id"]]["integrity"] == "VERIFIED"
        assert runs[row["run_id"]]["seed"] == 95321
        assert runs[missing["run_id"]]["kpi"] is None
        assert runs[missing["run_id"]]["integrity"] == "REPLAY_ARTIFACT_UNAVAILABLE"
