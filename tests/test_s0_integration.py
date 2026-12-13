import json
from pathlib import Path

import pytest
import sumolib

from scripts.prepare_network import sha256
from scripts.run_smoke import ROOT
from scripts.validate_network import validate_route
from services.simulation import engine
from services.simulation.demand import write_demand
from services.simulation.kpi import verify_export

BUNDLE = ROOT / "datasets/processed/van-thanh-v2"
FIXTURE = pytest.mark.skipif(
    not (BUNDLE / "validation.json").is_file(), reason="Prepare the public Văn Thánh bundle first."
)


def test_missing_bundle_duplicate_and_bad_config(tmp_path):
    with pytest.raises(FileNotFoundError):
        engine.run(Path("missing"), tmp_path, "bad-bundle", "morning", 100, 42)
    result = json.loads((tmp_path / "bad-bundle/manifest.json").read_text())
    assert result["status"] == "failed" and result["errors"]
    with pytest.raises(FileExistsError):
        engine.run(Path("missing"), tmp_path, "bad-bundle", "morning", 100, 42)
    with pytest.raises(ValueError, match="Invalid runtime limits"):
        engine.run(Path("missing"), tmp_path, "invalid", "morning", 100, 42, max_sim_s=-1)


@FIXTURE
def test_gis_bundle_and_demand(tmp_path):
    report = json.loads((BUNDLE / "validation.json").read_text())
    assert report["status"] == "PASS"
    assert report["network_sha256"] == sha256(BUNDLE / "network.net.xml")
    assert not report["protected_conflicts"] and report["static_programs"] > 0
    assert report["oneway_edges_audited"] > 100 and not report["oneway_directions_reversed"]
    assert report["ignored_osm_restrictions_guarded"]
    net = sumolib.net.readNet(str(BUNDLE / "network.net.xml"))
    with pytest.raises(ValueError, match="Unknown route edge"):
        validate_route(net, ["fake-1", "fake-2"], "passenger")
    edge = next(item for item in net.getEdges() if item.allows("passenger"))
    with pytest.raises(ValueError, match="Illegal movement"):
        validate_route(net, [edge.getID(), edge.getID()], "passenger")
    report = write_demand(BUNDLE / "network.net.xml", tmp_path, "offpeak", 100, 42)
    assert report["trips"] == 100 and len(report["vehicles_by_type"]) == 4
    assert report["scheduled_synthetic_bus_stops"] > 0
    with pytest.raises(ValueError):
        write_demand(BUNDLE / "network.net.xml", tmp_path, "unsupported", 100, 42)


@FIXTURE
@pytest.mark.simulation
def test_traci_to_export_with_incomplete_trips(tmp_path):
    report = engine.run(BUNDLE, tmp_path, "truncated", "morning", 100, 42, max_sim_s=120)
    assert report["status"] == "completed"
    assert report["end_reason"] == "simulation_horizon_reached"
    assert report["steps"] == 120
    assert report["kpi"]["unfinished_vehicles"] > 0
    assert report["kpi"]["scheduled_vehicles"] == 100
    assert report["traci_version"][0] > 0
    path = tmp_path / "truncated"
    for name in (
        "trips",
        "kpi",
        "edge-series",
        "queue-series",
        "junction-series",
        "network-series",
        "vehicle-kpi",
    ):
        verify_export(path, name)
    frames = [json.loads(line) for line in (path / "snapshots.jsonl").read_text().splitlines()]
    assert [f["sim_time_s"] for f in frames] == [0, 60, 120]
    assert all(f["schema_version"] == 1 for f in frames)
    assert any(item["traffic_light_state"] for f in frames for item in f["entities"])


@FIXTURE
@pytest.mark.simulation
def test_lost_connection_and_wall_limit(tmp_path, monkeypatch):
    actual = engine.connection_to_sumo
    processes = []

    def disconnected(port, process):
        processes.append(process)
        raise ConnectionError(f"synthetic disconnected TraCI port {port}")

    monkeypatch.setattr(engine, "connection_to_sumo", disconnected)
    with pytest.raises(ConnectionError):
        engine.run(BUNDLE, tmp_path, "socket-failed", "morning", 100, 42)
    assert all(process.poll() is not None for process in processes)
    manifest = json.loads((tmp_path / "socket-failed/manifest.json").read_text())
    assert manifest["status"] == "failed" and manifest["kpi"] is None
    monkeypatch.setattr(engine, "connection_to_sumo", actual)
    with pytest.raises(TimeoutError, match="Wall-clock"):
        engine.run(BUNDLE, tmp_path, "wall-failed", "morning", 100, 42, wall_limit=0.001)
    manifest = json.loads((tmp_path / "wall-failed/manifest.json").read_text())
    assert manifest["status"] == "failed" and "TimeoutError" in manifest["errors"][0]
