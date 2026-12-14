import json
import os
import subprocess
import sys
from dataclasses import replace
from decimal import Decimal

import pytest

from scripts.phase03f1_fixtures import alter, make_claim
from scripts.run_phase03f1 import experiment_a, verify_evidence
from services.cms.contracts import citizen_contract, dashboard_contract
from services.cms.domain import Claim, Trip, resolve
from services.cms.engine import evaluate
from services.cms.lifecycle import TripSession
from services.cms.person_delay import Delay, paired_outcomes, summarize
from services.cms.policy import PLAN_PATH, REFERENCE, Policy, Registry, display, threshold

CLOCK = 1000


@pytest.fixture(scope="module")
def registry():
    return Registry.load()


def make_trip(mode="car", occupants=1, context="normal", **updates):
    values = {
        "trip_id": "syn-trip-test",
        "scenario_id": "syn-scenario-test",
        "vehicle_class": mode,
        "travel_mode": mode,
        "occupancy": occupants,
        "original_departure_s": 1040,
        "planned_route": ("syn-edge-a", "syn-edge-b"),
        "context": context,
        "consent": "OPTED_IN",
        "response": "accepted",
        "created_s": 800,
        "expires_s": 1200,
        "policy_version": REFERENCE,
    }
    return Trip(**(values | updates))


def claims_for(trip, **updates):
    values = {
        "urgency": "routine",
        "occupancy": trip.occupancy,
        "mode": trip.travel_mode,
        "accessibility": False,
        "response": trip.response,
        "emergency_duty": False,
    } | updates
    return [
        make_claim(trip, kind, value, CLOCK) for kind, value in values.items() if value is not None
    ]


def test_formula_reconstructs_exact_contributions(registry):
    trip = make_trip("bus", 4)
    info = evaluate(
        trip, claims_for(trip, urgency="scheduled_care", accessibility=True), registry, CLOCK
    )
    assert info["status"] == "SCORE_AVAILABLE"
    assert Decimal(info["raw_score"]) == Decimal("82.5")
    assert sum(Decimal(v["contribution"]) for v in info["components"].values()) == Decimal("82.5")
    assert info["display_score"] == "82.50"
    assert info["reference_threshold"] == "P1"
    assert any("20.00 điểm" in line and "xe buýt" in line for line in info["explanations_vi"])
    assert (
        evaluate(
            trip, claims_for(trip, urgency="scheduled_care", accessibility=True), registry, CLOCK
        )
        == info
    )


def test_threshold_cases_and_exact_rounding(registry):
    assert len(experiment_a(registry)) == 10
    assert display(Decimal("69.999")) == "70.00"
    assert threshold("69.999", registry.thresholds) == "P2"
    for invalid in ("nan", "inf", 101, -1):
        with pytest.raises(ValueError, match="out_of_range"):
            threshold(invalid, registry.thresholds)


@pytest.mark.parametrize("weight", ["-0.1", "0.2", "NaN", "Infinity"])
def test_invalid_weights(weight):
    item = json.loads(PLAN_PATH.read_text(encoding="utf-8"))["policy_registry"][0]
    item["weights"]["U"] = weight
    with pytest.raises(ValueError, match="invalid_research_policy"):
        Policy.from_record(item, Decimal("0.000000001"))


def test_reference_weights_and_policy_mismatch(registry):
    assert sum(registry.policies[REFERENCE].weights.values()) == 1
    trip = make_trip()
    result = evaluate(trip, claims_for(trip), registry, CLOCK, "CMS_RESEARCH_NO_F_V1")
    assert result["status"] == "POLICY_UNRESOLVED" and result["raw_score"] is None
    assert result["normal_travel_available"]
    unknown = replace(trip, policy_version="CMS_RESEARCH_UNREGISTERED")
    assert evaluate(unknown, claims_for(unknown), registry, CLOCK)["status"] == "POLICY_UNRESOLVED"


@pytest.mark.parametrize("occupants", [-1, 6])
def test_invalid_occupancy_never_supplies_tier(registry, occupants):
    trip = make_trip(occupants=occupants)
    result = evaluate(trip, claims_for(trip), registry, CLOCK)
    assert "INVALID_OCCUPANCY" in result["explanation_codes"]
    assert result["components"]["O"]["value"] is None
    assert all(level is None for level in result["variant_levels"].values())


def test_occupancy_conflict_zero_saturation_and_car_two(registry):
    trip = make_trip(occupants=2)
    partial = evaluate(trip, claims_for(trip), registry, CLOCK)
    assert partial["components"]["M"]["reason"] == "MODE_UNRESOLVED"
    assert list(map(Decimal, partial["score_interval"])) == [Decimal(20), Decimal(40)]
    assert partial["raw_score"] is None
    conflict = evaluate(trip, claims_for(trip, occupancy=3), registry, CLOCK)
    assert conflict["status"] == "CLAIM_CONFLICT"
    bus = make_trip("bus", 12)
    assert evaluate(bus, claims_for(bus), registry, CLOCK)["components"]["O"]["value"] == "1"
    empty = make_trip("bus", 0)
    assert evaluate(empty, claims_for(empty), registry, CLOCK)["components"]["O"]["value"] == "0"


@pytest.mark.parametrize(
    "state, trace",
    [
        ("missing", "MISSING"),
        ("expired", "EXPIRED"),
        ("revoked", "REVOKED"),
        ("unverified", "UNVERIFIED"),
        ("conflicting", "CONFLICTING"),
    ],
)
def test_bad_claim_never_becomes_value(registry, state, trace):
    trip = make_trip()
    result = evaluate(trip, alter(claims_for(trip), "urgency", state, CLOCK), registry, CLOCK)
    assert result["claim_states"]["urgency"] == trace
    assert result["components"]["U"]["value"] is None
    assert result["reference_threshold"] is None
    assert result["normal_travel_available"]


def test_future_claim_and_duplicate_claim_rejected(registry):
    trip = make_trip()
    item = make_claim(trip, "urgency", "routine", CLOCK)
    assert resolve([replace(item, issued_s=CLOCK + 1)], "urgency", CLOCK)[1] == "UNVERIFIED"
    with pytest.raises(ValueError, match="duplicate_claim_id"):
        evaluate(trip, [item, item], registry, CLOCK)


@pytest.mark.parametrize("response", ["no_offer", "fixed_schedule", "declined"])
def test_f_reason_and_ablation(registry, response):
    trip = make_trip(response=response)
    reference = evaluate(trip, claims_for(trip), registry, CLOCK)
    assert reference["components"]["F"]["value"] == ("0" if response == "declined" else None)
    changed = replace(trip, policy_version="CMS_RESEARCH_NO_F_V1")
    result = evaluate(changed, claims_for(changed), registry, CLOCK)
    assert result["status"] == "SCORE_AVAILABLE" and "F" not in result["missing_components"]


@pytest.mark.parametrize("mode", ["ambulance", "fire_truck"])
def test_p0_requires_fresh_duty_and_is_independent(registry, mode):
    trip = make_trip(mode, 3, "unknown")
    claims = claims_for(trip, emergency_duty=True)
    result = evaluate(trip, claims, registry, CLOCK)
    assert result["emergency_reference"] and set(result["variant_levels"].values()) == {"P0"}
    assert result["reference_threshold"] != "P0"
    for state in ("missing", "expired", "revoked", "conflicting"):
        assert not evaluate(trip, alter(claims, "emergency_duty", state, CLOCK), registry, CLOCK)[
            "emergency_reference"
        ]
    assert not evaluate(trip, claims_for(trip), registry, CLOCK)["emergency_reference"]


def test_private_urgent_trip_is_not_p0(registry):
    trip = make_trip()
    assert not evaluate(trip, claims_for(trip, urgency="emergency_transport"), registry, CLOCK)[
        "emergency_reference"
    ]
    forged = evaluate(trip, claims_for(trip, emergency_duty=True), registry, CLOCK)
    assert "emergency_duty" in forged["conflicts"]


def test_context_matrix_and_conflicts(registry):
    trip = make_trip("bus", 1, "peak")
    result = evaluate(trip, claims_for(trip), registry, CLOCK)
    assert result["context_level"] == "P1" and result["reference_threshold"] == "P3"
    assert result["variant_levels"] == {
        "threshold_only": "P3",
        "context_only": "P1",
        "context_override": "P1",
        "conservative_unresolved": None,
    }
    full = replace(trip, occupancy=20)
    intersect = evaluate(full, claims_for(full), registry, CLOCK)
    assert intersect["context_rows"] == {"bus_group": "P1", "high_occupancy": "P2"}
    assert intersect["context_level"] is None
    freight = make_trip("delivery", 1, "peak", clock_hour=8)
    assert evaluate(freight, claims_for(freight), registry, CLOCK)["context_level"] is None
    freight = replace(freight, clock_hour=9)
    assert evaluate(freight, claims_for(freight), registry, CLOCK)["context_level"] == "P3"
    bicycle = make_trip("motorcycle", 1, "rain_flood", flood_detour=True)
    assert evaluate(bicycle, claims_for(bicycle), registry, CLOCK)["context_level"] == "P3"


def test_guest_has_planner_and_operator_bus_context_only(registry):
    trip = make_trip("bus", 20, consent="DECLINED")
    result = evaluate(trip, claims_for(trip), registry, CLOCK)
    assert result["raw_score"] is None and result["context_level"] == "P2"
    assert "normal_travel_available" in result and result["normal_travel_available"]
    view = citizen_contract(result)
    assert view["current_trip"] is None and view["basic_planning_available"]


@pytest.mark.parametrize(
    "bad",
    [
        {"cluster_id": 3},
        {"person_id": "p"},
        {"trip_id": "real-account"},
        {"data_class": "OBSERVED"},
    ],
)
def test_private_input_mismatch(bad):
    with pytest.raises((TypeError, ValueError)):
        make_trip(**bad)


def test_cross_trip_claim_rejected(registry):
    trip = make_trip()
    other = replace(trip, trip_id="syn-trip-other")
    with pytest.raises(ValueError, match="scope"):
        evaluate(other, claims_for(trip), registry, CLOCK)


@pytest.mark.parametrize("cause", ["COMPLETED", "EXPIRED", "REVOKED"])
def test_lifecycle_terminal_purge(registry, cause):
    trip = make_trip(status="CREATED")
    claims = claims_for(trip)
    session = TripSession(trip, claims, registry)
    assert session.read(999)["current_trip"] is None
    session.activate(CLOCK)
    assert session.read(CLOCK)["trip_scope"] == trip.trip_id
    if cause == "EXPIRED":
        terminal = session.read(1200)
    else:
        terminal = session.close(cause, 1001)
    assert terminal == {
        "state": "PURGED",
        "purge_cause": cause,
        "normal_travel_available": True,
        "current_trip": None,
    }
    assert session._trip is None and session._claims == ()
    assert citizen_contract(terminal)["persistence"] == "NO_STORE"
    with pytest.raises(ValueError, match="clock_rollback"):
        session.read(900)


def test_appeal_same_trip_updates_atomic_and_rejects_stale(registry):
    trip = make_trip(status="CREATED", occupants=2)
    base = alter(claims_for(trip), "occupancy", "conflicting", CLOCK)
    session = TripSession(trip, base, registry)
    session.activate(CLOCK)
    assert session.read(CLOCK)["status"] == "CLAIM_CONFLICT"
    corrected = make_claim(trip, "occupancy", 3, CLOCK, issuer="mock-review", suffix="fix")
    with pytest.raises(ValueError, match="invalid_mock_correction"):
        session.correct(replace(corrected, issued_s=850, expires_s=CLOCK), CLOCK)
    with pytest.raises(ValueError, match="invalid_occupancy_correction"):
        session.correct(replace(corrected, value=6), CLOCK)
    result = session.correct(corrected, CLOCK)
    assert result["current_trip"]["status"] == "SCORE_AVAILABLE"
    assert "O" in result["changed_components"] and "M" in result["changed_components"]
    assert result["current_trip"]["policy_version"] == REFERENCE
    session.close("REVOKED", CLOCK + 1)
    with pytest.raises(ValueError, match="active_consent"):
        session.correct(corrected, CLOCK + 1)


def test_delay_censoring_unknown_occupancy_and_paired_denominator():
    paid = Delay("bus", 10, 11, 40, 60, 10, 20, "SYNTHETIC_ASSUMPTION", 1.25)
    unknown = Delay("car", 10, 12, None, 60, 12, None, "MISSING")
    unstarted = Delay("car", 15, None, None, 60, 12, 1, "SYNTHETIC_ASSUMPTION", 1)
    result = summarize([paid, unknown, unstarted])
    assert result["person_delay_completed_person_s"] == 400
    assert result["vehicle_delay_all_lower_bound_s"] == 91
    assert result["person_delay_all_lower_bound_person_s"] is None
    assert result["censored"] == 2 and result["undeparted"] == 1
    assert summarize([paid])["weighted_person_delay_sensitivity_all_lower_bound_person_s"] == 500
    baseline = {"a": paid, "b": unknown}
    other = {"a": replace(paid, arrival_s=50), "b": unknown}
    paired = paired_outcomes(baseline, other, {"a": 10, "b": 20}, {"a": 11, "b": 50})
    assert paired["paired_completed"] == 1 and paired["excluded_from_exact_delta"] == 1
    assert paired["worst_observed_harm_s"] == 10 and paired["cost_increase_rate"] == 1
    with pytest.raises(ValueError, match="mismatch"):
        paired_outcomes(baseline, {"a": paid}, {}, {})


def test_dashboard_aggregate_and_mock_current_contract(registry):
    trip = make_trip()
    decision = evaluate(trip, claims_for(trip), registry, CLOCK)
    delay = Delay("car", 10, 11, 40, 60, 10, 1, "SYNTHETIC_ASSUMPTION")
    dash = dashboard_contract(trip.scenario_id, REFERENCE, [decision], summarize([delay]))
    assert dash["scored"] == 1 and "trip_scope" not in json.dumps(dash)
    view = citizen_contract(decision)
    assert view["current_trip"]["trip_scope"] == trip.trip_id
    assert "claim_states" not in view["current_trip"]


def test_replay_rejects_changed_files(tmp_path):
    from scripts.run_phase03f1 import digest

    original = tmp_path / "metric.json"
    original.write_text("{}", encoding="utf-8")
    record = {
        "schema_version": 1,
        "purpose": "RESEARCH_SIMULATION",
        "files": {"metric.json": digest(original)},
    }
    assert (tmp_path / "manifest.json").write_text(json.dumps(record), encoding="utf-8")
    assert verify_evidence(tmp_path) == record
    original.write_text('{"changed": 1}', encoding="utf-8")
    with pytest.raises(ValueError, match="checksum_mismatch"):
        verify_evidence(tmp_path)


def test_claim_objects_never_accept_sensitive_issuer():
    with pytest.raises(ValueError, match="synthetic_claim"):
        Claim("syn-claim-test", "syn-trip-test", "occupancy", 1, 0, 10, issuer="government")


def test_cli_explanations_survive_legacy_windows_encoding():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "scripts.run_phase03f1",
            "demo",
            "--case",
            "12",
            "--response",
            "accepted",
        ],
        check=True,
        capture_output=True,
        env=os.environ | {"PYTHONIOENCODING": "cp1252"},
    )
    payload = json.loads(result.stdout.decode("utf-8"))
    assert payload["purpose"] == "RESEARCH_SIMULATION"
    assert any("điểm" in item for item in payload["initial"]["explanations_vi"])
