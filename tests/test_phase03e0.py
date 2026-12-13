import json
from collections import Counter
from dataclasses import replace
from types import SimpleNamespace

import pytest

from scripts.run_phase03e0 import verify
from services.signal_control.multi import Persistence, SignalNetwork, contrast
from services.signal_control.research_metrics import capacity_vc, delay_summary, travel_time_index
from services.signal_control.safety import (
    PhaseTransitionManager,
    Proposal,
    Queue,
    SafetyGate,
    SafetyViolation,
    State,
)


def test_capacity_unknown_and_calculated():
    assert capacity_vc(120, 900, None, 20, 40)["vc"] is None
    assert capacity_vc(120, 900, 1800, 41, 40)["vc"] is None
    assert capacity_vc(120, 900, 1800, 20, 40) == {
        "volume_veh_h": 480,
        "capacity_veh_h": 900,
        "vc": 480 / 900,
    }
    assert travel_time_index(60, None) is None
    assert travel_time_index(60, 30) == 2


def test_censored_occupancy_and_weighted_person():
    trips = [
        {"type": "bus", "departed": True, "arrival_s": 30, "scheduled_s": 0, "free_flow_s": 20},
        {"type": "bus", "departed": True, "arrival_s": None, "scheduled_s": 20, "free_flow_s": 20},
        {"type": "car", "departed": False, "arrival_s": None, "scheduled_s": 28, "free_flow_s": 20},
    ]
    result = delay_summary(trips, 50, {"bus": 20, "car": 1.5}, {"bus": 1.25, "car": 1})
    assert result["vehicle_delay_s"] == 22
    assert result["person_delay_s"] == 403
    assert result["weighted_person_delay_s"] == 503
    assert result["by_class"]["bus"]["unfinished"] == 1
    assert result["by_class"]["car"]["undeparted"] == 1
    assert result["mean_completed_s"] == 30
    unknown = delay_summary(trips, 50, {"bus": 20}, {"bus": 1.25})
    assert unknown["person_delay_s"] is unknown["weighted_person_delay_s"] is None


@pytest.fixture
def site_gate():
    phases = [("Gr", 20), ("yr", 3), ("rr", 2), ("rG", 20), ("ry", 3), ("rr", 2)]
    site = {
        "program_id": "0",
        "links": {
            0: [
                {
                    "from_lane": "a",
                    "to_lane": "x",
                    "to_edge": "x",
                    "downstream_storage_veh_proxy": 8,
                }
            ],
            1: [
                {
                    "from_lane": "b",
                    "to_lane": "y",
                    "to_edge": "y",
                    "downstream_storage_veh_proxy": 8,
                }
            ],
        },
        "foes": [(0, 1)],
        "phases": [
            {"state": lamps, "duration_s": duration, "next": (i + 1) % 6}
            for i, (lamps, duration) in enumerate(phases)
        ],
    }
    settings = {
        "green_min_s": 10,
        "green_max_s": 26,
        "yellow_s": 3,
        "all_red_s": 2,
        "waiting_limit_s": 36,
        "spillback_occupancy_pct": 70,
    }
    return site, SafetyGate(site, settings, "graph")


def test_forecast_support_never_creates_speed(site_gate):
    site, _ = site_gate
    settings = {"identity": "test", "control_horizon_min": 5, "minimum_vehicle_samples": 15}
    model = Persistence(site, settings, {"x": 10, "y": 10})
    x = {"speed_mps": 5, "vehicle_count_mean": 0.4}
    unsupported = model.assess({"x": x, "y": None}, 60)
    assert unsupported["y"]["speed_mps"] is None
    assert contrast(site, 0, 3, unsupported, 0.1)[0] is None
    assert contrast(site, 0, 3, model.assess({"x": x, "y": x}, 60), 0.1)[0] is None
    distinct = model.assess({"x": x, "y": {**x, "speed_mps": 9}}, 60)
    assert contrast(site, 0, 3, distinct, 0.1)[0] == pytest.approx(0.4)


def test_approval_rejects_invalid_or_congested(site_gate):
    _, gate = site_gate
    lane = Queue(3, 2, 2, 10, 10, 5, 10, True)
    lanes = {key: lane for key in "abxy"}
    s = State(15, 15, "graph", 0, 5, 15, "Gr", lanes, {}, "0")
    clearance = gate.validate(replace(s, phase=1, lamps="yr"), Proposal(12, "invalid"))
    assert clearance.reason == "native_clearance_locked"
    assert gate.validate(s, Proposal(27, "invalid")).fallback
    assert gate.validate(s, Proposal(9, "invalid")).fallback
    assert gate.validate(replace(s, sample_s=14), Proposal(20, "stale")).fallback
    jam = replace(s, lanes={**lanes, "x": replace(lane, occupancy_pct=90)})
    assert gate.validate(jam, Proposal(25, "extension")).reason == "extension_blocked_downstream"


@pytest.mark.parametrize(
    "fault,expected",
    [
        ("conflict", "conflicting_actual_green"),
        ("gap", "actual_timeline_gap"),
        ("skip", "native_phase_skipped"),
        ("min", "green_duration_out_of_bounds"),
        ("max", "actual_phase_overrun"),
        ("yellow", "native_clearance_changed"),
        ("all-red", "native_clearance_changed"),
        ("red-service", "bounded_red_service_exceeded"),
    ],
)
def test_actual_monitor_rejects_abnormal_trace(site_gate, fault, expected):
    site, gate = site_gate
    if fault == "conflict":
        site["phases"][0]["state"] = "GG"
    monitor = PhaseTransitionManager(site, gate.settings)

    def state(t, p):
        return State(t, t, "graph", p, 0, 0, site["phases"][p]["state"], {}, {}, "0")

    with pytest.raises(SafetyViolation, match=expected):
        if fault == "red-service":
            monitor.last_service[1] = -38
        monitor.verify(state(0, 0))
        if fault in ("gap", "skip", "min"):
            monitor.verify(state(2 if fault == "gap" else 1, 3 if fault == "skip" else 1))
        elif fault == "max":
            for second in range(1, 28):
                monitor.verify(state(second, 0))
        elif fault == "yellow":
            for second in range(1, 23):
                phase = 0 if second < 20 else 1 if second < 22 else 2
                monitor.verify(state(second, phase))
        elif fault == "all-red":
            for second in range(1, 25):
                phase = 0 if second < 20 else 1 if second < 23 else 2 if second < 24 else 3
                monitor.verify(state(second, phase))


def test_owner_fail_stop_and_loss_notification(tmp_path):
    class Mock:
        def __init__(self, key):
            self.id = key
            self.steps = []
            self.failure = Counter()

        def start(self, link, output, manifest):
            self.link = link
            self.manifest = manifest

        def step(self, t):
            self.steps.append(t)
            if self.id == "C1" and t == 2:
                self.manifest["signal_stop_reason"] = "injected"
                raise SafetyViolation("injected")

        def connection_lost(self, exc):
            self.failure[type(exc).__name__] += 1

    children = [Mock(f"C{i}") for i in range(3)]
    network = SignalNetwork(children)
    link = SimpleNamespace()
    manifest = {}
    network.start(link, tmp_path, manifest)
    network.step(1)
    with pytest.raises(SafetyViolation):
        network.step(2)
    assert [child.steps for child in children] == [[1, 2], [1, 2], [1]]
    assert all(child.link is link for child in children)
    assert manifest["signal_stop_reason"] == "injected"
    network.connection_lost(OSError())
    assert all(child.failure["OSError"] == 1 for child in children)


def test_replay_legacy_and_changed_stream(tmp_path):
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"run_id": "legacy", "status": "completed"}), encoding="utf-8")
    assert verify(tmp_path)["status"] == "LEGACY_READ_ONLY"
    manifest.write_text(
        json.dumps(
            {
                "run_id": "new",
                "schema_version": 2,
                "status": "failed",
                "streams": {"log": "bad"},
            }
        ),
        encoding="utf-8",
    )
    (tmp_path / "log").write_text("changed", encoding="utf-8")
    with pytest.raises(ValueError, match="Unverified replay stream"):
        verify(tmp_path)
