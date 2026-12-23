import json
from pathlib import Path

import pytest

from scripts.run_phase03g import replay
from services.unified.catalog import CATALOG, FIXTURE, V2, states
from services.unified.classification import current_state, speed_label, visual_token
from services.unified.common import PLAN, V2_NETWORK, lines, read
from services.unified.contracts import EventStore, forecast_error, payload_ok, schema
from services.unified.orchestrator import Request, cancel, export, live, verify
from services.unified.publish import kpi_data

CFG = read(PLAN)["classification"]


@pytest.mark.parametrize(
    ("speed", "limit", "expected"),
    [
        (0, 10, "CONGESTED"),
        (4.99, 10, "CONGESTED"),
        (5, 10, "SLOW"),
        (7.49, 10, "SLOW"),
        (7.5, 10, "CLEAR"),
        (None, 10, "UNKNOWN"),
        (5, 0, "UNKNOWN"),
        (True, 10, "UNKNOWN"),
        (float("nan"), 10, "UNKNOWN"),
    ],
)
def test_classification_boundary(speed, limit, expected):
    assert speed_label(speed, limit, CFG) == expected


@pytest.mark.parametrize(
    ("ratio", "expected"),
    [
        (0.69, "VC_FREE"),
        (0.70, "VC_SLOW"),
        (0.95, "VC_CONGESTED"),
        (1.2, "VC_STOP"),
    ],
)
def test_visual_tokens_require_capacity_provenance(ratio, expected):
    assert visual_token(ratio) == "UNKNOWN"
    assert visual_token(ratio, "DECLARED_SYNTHETIC_CAPACITY") == expected
    assert current_state(0, 10, CFG, ratio).visual_severity_token == "UNKNOWN"


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        (("a", "a", 300, 60, 60, 90, 360), None),
        (("a", "b", 300, 60, 60, 90, 360), "INCOMPATIBLE_NETWORK"),
        (("a", "a", 1800, 60, 60, 90, 1860), "UNSUPPORTED_HORIZON"),
        (("a", "a", 300, 59, 60, 90, 359), "NON_CAUSAL_OR_WRONG_TARGET"),
        (("a", "a", 900, 120, 120, 119, 1020), "NON_CAUSAL_OR_WRONG_TARGET"),
        (("a", "a", 300, 60, 60, 90, 960), "NON_CAUSAL_OR_WRONG_TARGET"),
        (("a", "a", 300, 60, 60, 181, 360), "STALE_FORECAST"),
        (("a", "a", 300, True, 60, 90, 360), "INVALID_SIMULATION_TIME"),
    ],
)
def test_forecast_clock_gates(args, expected):
    assert forecast_error(*args) == expected


def test_catalog_separates_graphs_and_current_fallback():
    assert CATALOG["S3-FIXTURE"].network == FIXTURE
    assert CATALOG["S3-DPLA-OFF"].dpla == "DISABLED"
    assert states(CATALOG["S2-ROUTING-PILOT"], "off")["forecast"]["status"] == "FALLBACK"
    assert states(CATALOG["S0"], "off")["dpla"]["status"] == "BLOCKED"


def test_manifest_replay_export_and_tamper(tmp_path):
    root = tmp_path / "runs"
    req = Request("blocked-example", "V2-S3", V2, 95321, "low")
    m = live(req, root)
    assert m["status"] == "BLOCKED"
    path = root / req.run_id
    assert verify(path) == m
    assert not (path / "raw").exists()
    assert not cancel(path)["accepted"]
    r = replay(path, "simulation_status")
    assert r["mode"] == "RECORDED REPLAY" and r["status"] == "BLOCKED"
    assert r["events"][0]["data_source"] == "RECORDED"
    assert export(path, tmp_path / "run.zip")["sha256"]
    with (path / "events.jsonl").open("a") as f:
        f.write("{}\n")
    with pytest.raises(ValueError, match="CHECKSUM"):
        verify(path)


@pytest.mark.parametrize(
    ("scenario", "network", "forecast", "model", "code"),
    [
        ("S3-FIXTURE", V2, "off", None, "NETWORK_SCENARIO_MISMATCH"),
        ("S0", V2, "h15", None, "FORECAST_SCENARIO_MISMATCH"),
        ("S2-ROUTING-PILOT", V2, "h15", "untrusted", "INVALID_MODEL_VERSION"),
        ("S2-DEPARTURE-PILOT", V2, "off", None, "DEPARTURE_REFERENCE_UNAVAILABLE"),
    ],
)
def test_compatibility_is_checked_before_start(tmp_path, scenario, network, forecast, model, code):
    if not (V2_NETWORK / "network.net.xml").is_file():
        pytest.skip("local registered SUMO graph is not built")
    req = Request("gate", scenario, network, 1, "low", forecast, model)
    result = live(req, tmp_path)
    assert result["status"] == "BLOCKED"
    assert result["error_code"] == code
    assert result["sim_time_s"] is None


def test_event_allowlist_units_schema_and_null(tmp_path):
    store = EventStore(tmp_path / "events.jsonl", "a", "S0", None, "PROVISIONAL")
    store.emit("kpi_summary", {"person_delay_person_s": None, "vehicle_delay_s": 0}, 0)
    (event,) = list(lines(store.path))
    assert event["units"] == {
        "sim_time_s": "second",
        "person_delay_person_s": "person-second",
        "vehicle_delay_s": "second",
    }
    assert event["payload"]["person_delay_person_s"] is None
    spec = schema()
    assert set(spec["required"]) == set(event)
    stored = Path("schemas/phase03g-event-v1.schema.json")
    assert json.loads(stored.read_text("utf-8-sig")) == spec
    for field in ("name", "phone", "vneid", "token", "score"):
        with pytest.raises(ValueError, match="PRIVATE"):
            payload_ok("cms_research_result", {field: "withheld"})
    with pytest.raises(ValueError, match="TYPE"):
        payload_ok("kpi_summary", {"scheduled": True})


def test_ordinary_sumo_kpi_record_supports_single_row_array(tmp_path):
    (tmp_path / "kpi.json").write_text('[{"scheduled_vehicles":48}]', encoding="utf-8")
    assert kpi_data(tmp_path, {}) == {"scheduled_vehicles": 48}


def test_kpi_summary_names_vehicle_delay_basis():
    from services.unified.publish import kpi_summary_payload

    v2 = kpi_summary_payload({"scheduled_vehicles": 9, "total_time_loss_s": 4833.2}, 3766)
    assert v2["vehicle_delay_s"] == 4833.2
    assert v2["vehicle_delay_basis"] == "SUMO_TIME_LOSS_COMPLETED"
    assert v2["person_delay_person_s"] is None
    fixture = kpi_summary_payload(
        {"vehicle_delay_all_lower_bound_s": 1.0, "total_time_loss_s": 9.0}, 10
    )
    assert fixture["vehicle_delay_s"] == 1.0
    assert fixture["vehicle_delay_basis"] == "ALL_TRIPS_LOWER_BOUND"
    payload_ok("kpi_summary", v2)
    assert kpi_summary_payload({}, 1)["vehicle_delay_basis"] is None
