"""Safety constraints, failures, policy separation and actual SUMO clearances."""

import json
from collections import defaultdict
from dataclasses import replace
from datetime import UTC
from io import StringIO
from random import Random
from types import SimpleNamespace

import pytest
from traci import constants as tc
from traci.exceptions import FatalTraCIError

from scripts.run_signal_experiment import fixture, fixture_gate
from services.signal_control.controller import SignalController
from services.signal_control.forecast import ForecastAdapter
from services.signal_control.network import qualify
from services.signal_control.observer import Minute
from services.signal_control.policies import propose
from services.signal_control.safety import (
    Approval,
    PhaseTransitionManager,
    Proposal,
    Queue,
    SafetyGate,
    SafetyViolation,
    State,
)


@pytest.fixture
def setup_site():
    phases = [
        {"state": value, "duration_s": duration, "next": (i + 1) % 6}
        for i, (value, duration) in enumerate(
            [("Gr", 20), ("yr", 3), ("rr", 2), ("rG", 20), ("ry", 3), ("rr", 2)]
        )
    ]
    site = {
        "id": "test",
        "phases": phases,
        "foes": [(0, 1)],
        "program_id": "0",
        "links": {
            i: [
                {
                    "from_lane": f"in{i}",
                    "to_lane": f"out{i}",
                    "to_edge": f"edge{i}",
                    "downstream_storage_veh_proxy": 5,
                }
            ]
            for i in (0, 1)
        },
        "junction_ids": ["test"],
        "program_type": "static",
        "offset_s": 0,
        "unknown_links": [],
        "pedestrian_links": [],
        "all_incoming_lanes_have_e2": True,
    }
    settings = {
        "green_min_s": 10,
        "green_max_s": 30,
        "waiting_limit_s": 40,
        "yellow_s": 3,
        "all_red_s": 2,
        "spillback_occupancy_pct": 75,
        "forecast_weight": 2.5,
        "forecast_ttl_s": 60,
    }
    lanes = {lane: Queue(0, 0, 0, 0, 0, None, 0, True) for lane in ("in0", "in1", "out0", "out1")}
    return site, settings, State(15, 15, "graph", 0, 15, 5, "Gr", lanes, {}, "0")


def test_audit_rejects_conflicts_or_missing_coverage(setup_site):
    site, _, _ = setup_site
    assert qualify(site) == []
    active_conflict = [{**r, "state": "GG"} if i == 0 else r for i, r in enumerate(site["phases"])]
    assert "protected_green_conflict" in qualify({**site, "phases": active_conflict})
    assert "incomplete_e2_lane_coverage" in qualify({**site, "all_incoming_lanes_have_e2": False})
    assert "pedestrian_conflicts_need_validation" in qualify({**site, "pedestrian_links": [0]})


def test_gate_min_max_clearance_and_spillback(setup_site):
    site, settings, state = setup_site
    gate = SafetyGate(site, settings, "graph")
    assert gate.validate(state, Proposal(25, "extend")).remaining_s == 10
    assert gate.validate(state, Proposal(16, "shorten")).remaining_s == 1
    assert gate.validate(state, Proposal(8, "bad")).reason == "invalid_green_target"
    assert gate.validate(state, Proposal(31, "bad")).fallback
    assert gate.validate(state, Proposal(float("nan"), "bad")).fallback
    yellow = replace(state, phase=1, lamps="yr")
    assert gate.validate(yellow, Proposal(25, "bad")).reason == "native_clearance_locked"
    blocked = replace(
        state, lanes={**state.lanes, "out0": replace(state.lanes["out0"], occupancy_pct=85)}
    )
    assert gate.validate(blocked, Proposal(25, "extend")).reason == "extension_blocked_downstream"
    blocked = replace(state, lanes={**state.lanes, "out1": replace(state.lanes["out1"], count=5)})
    assert (
        gate.validate(blocked, Proposal(16, "shorten")).reason == "early_switch_blocked_downstream"
    )


@pytest.mark.parametrize(
    "defect,reason",
    [
        ("stale", "stale_state"),
        ("wrong-graph", "graph_version_mismatch"),
        ("missing-detector", "missing_or_invalid_detector_state"),
        ("missing-reading", "missing_or_invalid_detector_state"),
    ],
)
def test_sensor_fault_resumes_native(setup_site, defect, reason):
    site, settings, state = setup_site
    gate = SafetyGate(site, settings, "graph")
    extended = replace(state, remaining_s=12)
    if defect == "stale":
        extended = replace(extended, sample_s=14)
    elif defect == "wrong-graph":
        extended = replace(extended, graph_sha256="foreign")
    else:
        row = extended.lanes["in0"]
        lost = (
            replace(row, detectors_present=False)
            if defect == "missing-detector"
            else (replace(row, count=None))
        )
        extended = replace(extended, lanes={**extended.lanes, "in0": lost})
    result = gate.validate(extended, Proposal(28, "extend"))
    assert result == Approval(5, reason, False, True)
    assert (
        gate.validate(
            replace(extended, phase=2, lamps="rr"), Proposal(26, "extend"), reason
        ).remaining_s
        is None
    )


def test_monitor_generated_sequences_and_wait_bound(setup_site):
    site, settings, state = setup_site
    random = Random(7100)
    actual = PhaseTransitionManager(site, settings)
    second = 0
    for _ in range(30):
        for i, phase in enumerate(site["phases"]):
            duration = random.randint(10, 30) if "G" in phase["state"] else phase["duration_s"]
            for spent in range(duration):
                actual.verify(
                    replace(state, time_s=second, phase=i, lamps=phase["state"], spent_s=spent)
                )
                second += 1
    assert actual.transitions == 179
    assert actual.max_service_gap_s <= settings["waiting_limit_s"]


@pytest.mark.parametrize(
    "invalid_phase,invalid_lamps,reason",
    [
        (3, "rG", "native_phase_skipped"),
        (0, "GG", "unexpected_native_program_or_lamps"),
        (1, "yr", "green_duration_out_of_bounds"),
    ],
)
def test_monitor_detects_unsafe_actual_transitions(
    setup_site, invalid_phase, invalid_lamps, reason
):
    site, settings, state = setup_site
    monitor = PhaseTransitionManager(site, settings)
    monitor.verify(replace(state, time_s=0))
    with pytest.raises(SafetyViolation, match=reason):
        monitor.verify(replace(state, time_s=1, phase=invalid_phase, lamps=invalid_lamps))


def test_minute_is_closed_and_zero_is_observed():
    interval = Minute()
    row = {
        tc.LAST_STEP_VEHICLE_NUMBER: 1,
        tc.LAST_STEP_MEAN_SPEED: 0,
        tc.VAR_WAITING_TIME: 1,
        tc.LAST_STEP_VEHICLE_ID_LIST: ("test",),
    }
    for _ in range(59):
        interval.append(row)
    assert interval.close(100) is None
    for _ in range(60):
        interval.append(row)
    assert interval.close(100)["speed_mps"] == 0
    empty = {**row, tc.LAST_STEP_VEHICLE_NUMBER: 0, tc.LAST_STEP_VEHICLE_ID_LIST: ()}
    for _ in range(60):
        interval.append(empty)
    assert interval.close(100) is None


def test_forecast_comparator_holds_with_missing_and_influences_when_available(setup_site):
    site, settings, state = setup_site
    gate = SafetyGate(site, settings, "graph")
    assert propose("pressure", state, gate) == propose("forecast-off", state, gate)
    for status in ("FALLBACK", "UNKNOWN", "UNAVAILABLE"):
        state = replace(state, forecast={"edge0": {"status": status, "used": False}})
        assert propose("forecast-on", state, gate) == propose("forecast-off", state, gate)
    with_data = replace(
        state, forecast={"edge0": {"status": "AVAILABLE", "used": True, "slowdown_index": 1}}
    )
    assert propose("forecast-on", with_data, gate).target_green_s < (
        propose("forecast-off", state, gate).target_green_s
    )


def test_failed_or_mismatched_registry_is_unavailable(tmp_path):
    adapter = ForecastAdapter(tmp_path, tmp_path, "bad", "wrong", {"edge0"}, "morning")
    status = adapter.assess({"edge0": {"speed_mps": 2}}, 60)["edge0"]
    assert status["status"] == "UNAVAILABLE" and not status["used"]


def test_forecast_outlier_and_shift_use_current_feedback_only(setup_site):
    adapter = ForecastAdapter.__new__(ForecastAdapter)
    adapter.graph = "graph"
    adapter.targets = ["edge0"]
    from datetime import datetime

    adapter.clock = datetime(2026, 12, 13, tzinfo=UTC)
    adapter.past = defaultdict(dict)
    adapter.calls = adapter.rows = 0
    adapter.static = {"edge0": {"speed_limit_mps": 15}}
    adapter.links = {}
    adapter.envelope = {"edge0": {"speed_mps": (0, 15), "density_veh_km": (1, 15)}}
    value = {"estimate": 500.0}
    adapter.engine = SimpleNamespace(
        registry={"data_version": "dataset"},
        batch_predict=lambda requests: [
            {"status": "AVAILABLE", "reason": "ok", "speed_mps": value["estimate"]}
            for _ in requests
        ],
    )
    reading = {"speed_mps": 10, "density_veh_km": 12}
    item = adapter.assess({"edge0": reading}, 60)["edge0"]
    assert item["reason"] == "invalid_forecast_value" and not item["used"]
    value["estimate"] = 2
    item = adapter.assess({"edge0": {**reading, "density_veh_km": 150}}, 120)["edge0"]
    assert item["reason"] == "distribution_shift" and not item["used"]
    item = adapter.assess({"edge0": reading}, 180)["edge0"]
    assert item["used"] and item["h15_mps"] == 2


def test_controller_exception_latches_safe_native(setup_site, monkeypatch):
    site, settings, state = setup_site
    target = SignalController(site, {"settings": settings, "network_sha256": "graph"}, "pressure")
    applied = []
    target.link = SimpleNamespace(
        trafficlight=SimpleNamespace(setPhaseDuration=lambda _, duration: applied.append(duration))
    )
    target.manifest = {"run_id": "test", "scenario_id": "S1", "seed": 1}
    target.streams["decisions"] = StringIO()

    def err(*args):
        raise RuntimeError("policy failure")

    monkeypatch.setattr("services.signal_control.controller.propose", err)
    target._decide(replace(state, remaining_s=10), 0)
    result = json.loads(target.streams["decisions"].getvalue())
    assert applied == [5]
    assert target.force_native
    assert result["approval"]["reason"] == "policy_exception:RuntimeError"
    assert result["execution"] == "green_duration_adjusted"


def test_observed_connection_loss_stops_simulation(setup_site, monkeypatch):
    site, settings, _ = setup_site
    target = SignalController(site, {"settings": settings, "network_sha256": "graph"}, "pressure")
    target.manifest = {}

    def disconnect(t):
        raise FatalTraCIError("socket closed")

    monkeypatch.setattr(target, "observe_actual", disconnect)
    with pytest.raises(FatalTraCIError, match="socket closed"):
        target.step(12)
    assert target.counts["connection_failure"] == 1
    assert target.manifest["signal_stop_reason"] == "connection_failure:FatalTraCIError"


@pytest.mark.simulation
def test_actual_sumo_all_red_and_green_fixture(tmp_path):
    directory = tmp_path / "fixture"
    rows = fixture(directory)
    assert fixture_gate(directory / "fixture-result.json")
    assert rows[0]["signal"]["duration_writes"] == 0
    assert any(row["signal"]["duration_writes"] for row in rows[1:])
    for policy in ("fixed", "actuated", "pressure"):
        records = (directory / policy / "signal-timeline.jsonl").read_text().splitlines()
        states = {json.loads(row)["lamps"] for row in records}
        assert "rrrr" in states
        assert {"GGrr", "rrGG", "yyrr", "rryy"} <= states


@pytest.mark.simulation
def test_actual_sumo_stale_data_returns_to_native(tmp_path, monkeypatch):
    class StaleAfterControl(SignalController):
        def observe(self, actual):
            sample = super().observe(actual)
            if self.policy != "fixed" and sample.time_s >= 30:
                sample = replace(sample, sample_s=sample.time_s - 1)
            return sample

    monkeypatch.setattr("scripts.run_signal_experiment.SignalController", StaleAfterControl)
    directory = tmp_path / "fault-fixture"
    rows = fixture(directory)
    assert all(row["signal"]["safety_violations"] == 0 for row in rows)
    reference = rows[0]
    assert reference["signal"]["fallbacks"] == 0
    for run in rows[1:]:
        assert run["signal"]["fallbacks"] > 0
        file = directory / run["control_policy"] / "decisions.jsonl"
        log = [json.loads(row) for row in file.read_text().splitlines()]
        assert any(row["fallback_reason"] == "stale_state" for row in log)
        assert all(row["execution"] == "native_timing" for row in log if "G" not in row["lamps"])


@pytest.mark.simulation
def test_actual_sumo_socket_shutdown_stops_and_persists_manifest(tmp_path, monkeypatch):
    class Disconnect(SignalController):
        def observe_actual(self, second):
            if self.policy == "actuated" and second == 30:
                self.link.close(wait=False)
            return super().observe_actual(second)

    monkeypatch.setattr("scripts.run_signal_experiment.SignalController", Disconnect)
    directory = tmp_path / "disconnect-fixture"
    with pytest.raises(FatalTraCIError):
        fixture(directory)
    result_path = directory / "actuated" / "manifest.json"
    outcome = json.loads(result_path.read_text())
    assert outcome["status"] == "failed"
    assert outcome["steps"] == 30
    assert outcome["signal"]["connection_failure"] == 1
