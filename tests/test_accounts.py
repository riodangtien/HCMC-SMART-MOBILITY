import pytest
from fastapi.testclient import TestClient

from services.backend.accounts import Accounts, check_password, hash_password
from services.backend.app import create_app
from services.backend.config import Settings
from services.backend.store import ServiceError, Store


def client(tmp_path, **kw):
    return TestClient(create_app(Settings(data=tmp_path, **kw)), base_url="http://localhost:8000")


def test_password_hash_roundtrip_and_salt():
    a, b = hash_password("correct horse"), hash_password("correct horse")
    assert a != b and a.startswith("scrypt$")
    assert check_password("correct horse", a) and not check_password("wrong", a)


def test_register_login_trip_and_logout(tmp_path):
    with client(tmp_path) as c:
        r = c.post("/v1/accounts", json={"username": "Lan.Nguyen", "password": "xe-buyt-2026"})
        assert r.status_code == 201
        assert r.json()["mode"] == "ACCOUNT" and r.json()["username"] == "lan.nguyen"
        assert r.json()["role"] == "citizen"
        trip = {"o": "e1", "d": "e2", "v": "motorcycle", "depart": 27600}
        assert c.put("/v1/accounts/me/trip", json=trip).json()["trip"] == trip
        assert c.get("/v1/accounts/me/trip").json()["trip"] == trip
        assert c.post("/v1/mock/session/logout").json()["mode"] == "GUEST"
        assert c.get("/v1/accounts/me/trip").status_code == 401
        bad = c.post("/v1/accounts/login", json={"username": "lan.nguyen", "password": "x" * 8})
        assert bad.status_code == 401 and bad.json()["error"]["code"] == "LOGIN_FAILED"
        ok = c.post(
            "/v1/accounts/login", json={"username": "lan.nguyen", "password": "xe-buyt-2026"}
        )
        assert ok.status_code == 200 and c.get("/v1/accounts/me").json()["username"] == "lan.nguyen"
        # a signed-in resident can report
        rep = c.post("/v1/mock/incidents", json={"category": "flooding", "note": "Ngập"})
        assert rep.status_code == 201 and rep.json()["alias"] == "lan.nguyen"
        taken = c.post("/v1/accounts", json={"username": "lan.nguyen", "password": "khac-mat-khau"})
        assert taken.json()["error"]["code"] == "USERNAME_TAKEN"


def test_lockout_after_repeated_failures(tmp_path):
    store = Store(tmp_path / "db.sqlite3")
    store.migrate()
    now = [1000.0]
    acc = Accounts(store, clock=lambda: now[0])
    acc.create("operator1", "dieu-hanh-123", "operator")
    for _ in range(5):
        with pytest.raises(ServiceError):
            acc.verify("operator1", "sai-mat-khau")
    with pytest.raises(ServiceError) as err:
        acc.verify("operator1", "dieu-hanh-123")
    assert err.value.code == "ACCOUNT_TEMPORARILY_LOCKED"
    now[0] += 301
    assert acc.verify("operator1", "dieu-hanh-123")["role"] == "operator"


def test_weak_passwords_and_bad_names_are_refused(tmp_path):
    store = Store(tmp_path / "db.sqlite3")
    store.migrate()
    acc = Accounts(store)
    for name, pw, code in [
        ("ab", "longenough", "USERNAME_3_TO_32_LOWERCASE"),
        ("good.name", "short", "PASSWORD_LENGTH_8_TO_128"),
        ("good.name", "good.name", "PASSWORD_TOO_WEAK"),
        ("good.name", "11111111", "PASSWORD_TOO_WEAK"),
    ]:
        with pytest.raises(ServiceError) as err:
            acc.create(name, pw)
        assert err.value.code == code


def test_lan_mode_needs_operator_for_decisions_and_disables_mock(tmp_path):
    with client(tmp_path, lan=True) as c:
        assert c.post("/v1/mock/sessions", json={"ttl_s": 60}).json()["error"]["code"] == (
            "MOCK_SESSIONS_LOCAL_ONLY"
        )
        c.post("/v1/accounts", json={"username": "dan", "password": "nguoi-dan-01"})
        inc = c.post("/v1/mock/incidents", json={"category": "congestion"}).json()
        denied = c.post(
            f"/v1/mock/incidents/{inc['incident_id']}/status", json={"status": "ACKNOWLEDGED"}
        )
        assert denied.status_code == 403
        assert denied.json()["error"]["code"] == "OPERATOR_ACCOUNT_REQUIRED"
        run = c.post(
            "/v1/runs",
            json={"scenario_id": "S0", "network_id": "van-thanh-v2", "seed": 1, "load": "pilot"},
        )
        assert run.json()["error"]["code"] == "OPERATOR_ACCOUNT_REQUIRED"
    Accounts(Store(tmp_path / "metadata.sqlite3")).create("dieuhanh", "dieu-hanh-123", "operator")
    with client(tmp_path, lan=True) as c:
        c.post("/v1/accounts/login", json={"username": "dieuhanh", "password": "dieu-hanh-123"})
        ok = c.post(
            f"/v1/mock/incidents/{inc['incident_id']}/status", json={"status": "ACKNOWLEDGED"}
        )
        assert ok.status_code == 200


def test_registration_can_be_closed(tmp_path):
    with client(tmp_path, registration=False) as c:
        r = c.post("/v1/accounts", json={"username": "someone", "password": "mat-khau-dai"})
        assert r.json()["error"]["code"] == "REGISTRATION_CLOSED"


def test_lan_accepts_private_hosts_and_refuses_public_ones(tmp_path):
    lan = Settings(data=tmp_path, lan=True)
    assert lan.bind_host == "0.0.0.0"
    assert lan.origin_allowed("http://192.168.1.20:8000")
    assert lan.origin_allowed("http://10.0.0.7:8000")
    assert not lan.origin_allowed("http://203.0.113.5:8000")
    assert not lan.origin_allowed("http://evil.example:8000")
    assert not lan.origin_allowed("http://192.168.1.20:9999")
    local = Settings(data=tmp_path)
    assert local.bind_host == "127.0.0.1" and not local.origin_allowed("http://192.168.1.20:8000")
    app = create_app(lan)
    with TestClient(app, base_url="http://192.168.1.20:8000") as c:
        assert c.get("/health/live").status_code == 200
    with TestClient(app, base_url="http://evil.example:8000") as c:
        assert c.get("/health/live").json()["error"]["code"] == "HOST_DENIED"


def test_duplicate_report_within_two_minutes_is_not_stored_twice(tmp_path):
    with client(tmp_path) as c:
        c.post("/v1/accounts", json={"username": "dan2", "password": "nguoi-dan-02"})
        body = {"category": "flooding", "note": "Ngập  sâu"}
        a = c.post("/v1/mock/incidents", json=body).json()
        b = c.post("/v1/mock/incidents", json=body).json()
        assert a["incident_id"] == b["incident_id"]
        assert len(c.get("/v1/mock/incidents").json()["incidents"]) == 1


def test_street_names_from_osm_and_free_flow_time(tmp_path):
    from services.backend.domain import free_flow_s, osm_names, way_id

    osm = tmp_path / "x.osm.xml"
    osm.write_text(
        '<osm><node id="1"/><way id="191666381"><tag k="highway" v="primary"/>'
        '<tag k="name" v="Điện Biên Phủ"/></way><way id="5"/></osm>',
        encoding="utf-8",
    )
    names = osm_names(str(osm))
    assert names == {"191666381": "Điện Biên Phủ"}
    assert names.get(way_id("-191666381#0")) == "Điện Biên Phủ"
    assert way_id(":junction_0") is None
    assert free_flow_s({"sources": ["freeflow"], "eta_s": 90.0}) == 90.0
    assert free_flow_s({"sources": ["freeflow", "observed"], "eta_s": 90.0}) is None
