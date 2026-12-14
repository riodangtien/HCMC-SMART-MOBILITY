"""A pending run cannot hold more subscribers than its configured budget."""

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from fastapi.testclient import TestClient  # noqa: E402
from starlette.websockets import WebSocketDisconnect  # noqa: E402

from services.backend.app import create_app  # noqa: E402
from services.backend.config import Settings  # noqa: E402
from services.backend.fs import Lease  # noqa: E402


def test_slow_subscriber_does_not_own_worker_or_prevent_resume(tmp_path):
    settings = Settings(data=tmp_path, max_subscribers=1)
    settings.prepare()
    lock = Lease(tmp_path / "worker.lock")
    assert lock.acquire()
    app = create_app(settings)
    try:
        with TestClient(app, base_url="http://localhost:8000") as client:
            q = {"scenario_id": "S0", "network_id": "van-thanh-v2", "seed": 1, "load": "low"}
            row, _ = app.state.store.create(q, None, 2)
            endpoint = f"/v1/runs/{row['run_id']}/events"
            base = "ws://localhost:8000" + endpoint
            with client.websocket_connect(base) as first:
                # This receiver stays connected while the second admission is attempted.
                with (
                    pytest.raises(WebSocketDisconnect) as refused,
                    client.websocket_connect(base),
                ):
                    pytest.fail("subscriber limit exceeded")
                assert refused.value.code == 1013
                assert first.receive_json()["type"] == "heartbeat"
            with client.websocket_connect(base + "?after=1") as resumed:
                assert resumed.receive_json()["reason"] == "CURSOR_AHEAD"
            assert client.get(f"/v1/runs/{row['run_id']}").json()["state"] == "QUEUED"
    finally:
        lock.close()
