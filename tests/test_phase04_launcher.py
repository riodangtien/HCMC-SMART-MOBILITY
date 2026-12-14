"""The launcher must correlate its health target and process ownership."""

from types import SimpleNamespace

import pytest

pytest.importorskip("fastapi")

from scripts import backend_server  # noqa: E402
from services.backend.config import Settings  # noqa: E402
from services.backend.store import Store  # noqa: E402
from services.unified.common import write  # noqa: E402


def test_check_rejects_owned_server_on_another_port(tmp_path, monkeypatch):
    settings = Settings(data=tmp_path, port=8126)
    settings.prepare()
    Store(settings.db).migrate()
    write(settings.data / "launcher.json", {"pid": 1, "port": 8000, "created": 1})
    monkeypatch.setattr(backend_server, "owner", lambda _: SimpleNamespace(pid=1))
    monkeypatch.setattr(
        backend_server,
        "Domain",
        lambda _: SimpleNamespace(
            readiness=lambda: {
                "v2_network": True,
                "forecast_registry": True,
                "sumo": True,
            }
        ),
    )
    assert backend_server.check(settings) == 3


def test_owner_ignores_non_backend_process(tmp_path, monkeypatch):
    settings = Settings(data=tmp_path)
    write(settings.data / "launcher.json", {"pid": 42, "created": 1, "port": 8000})
    process = SimpleNamespace(create_time=lambda: 1, cmdline=lambda: ["python", "another_app.py"])
    monkeypatch.setattr(backend_server.psutil, "Process", lambda _: process)
    assert backend_server.owner(settings) is None
