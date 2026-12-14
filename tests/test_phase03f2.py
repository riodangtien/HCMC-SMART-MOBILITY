"""Safety, lineage and compatibility tests for the isolated DPLA research fixture."""

import json
from dataclasses import replace

import pytest

from scripts.run_phase03f2 import jsonlines, run_one, selected_options, verify
from services.dpla.contracts import egress
from services.dpla.demand import classify, optimize, original
from services.dpla.fsm import (
    ABORT,
    ACTIVE,
    CLEAR,
    DEACT,
    FALLBACK,
    NORMAL,
    PRE,
    RETURN,
    LaneMachine,
    LaneSafetyGate,
    Transition,
)
from services.dpla.network import MANIFEST, NETWORK, NORMAL_CLASSES, PLAN, audit, build, load_json
from services.dpla.policy import Flows, Observation, PersonFlow, Policy, Predictor, trigger
from services.routing.graph import RouteGraph

REG = "DPLA_RESEARCH_REFERENCE_V1"


@pytest.fixture(scope="module")
def plan():
    return load_json(PLAN)


@pytest.fixture(scope="module")
def policy(plan):
    return Policy.from_plan(plan, REG)


@pytest.fixture(scope="module")
def network(tmp_path_factory):
    folder = tmp_path_factory.mktemp("dpla-network") / "fixture"
    build(folder)
    return folder


def obs(t, *, permissions=None, vc=0.9, ratio=0.2, **extra):
    return (
        Observation(
            t,
            t,
            t,
            1100,
            1050,
            Flows(10, 40, 8, 0, 0, vc, ratio),
            True,
            True,
            True,
            True,
            None,
            (),
            (),
            tuple(sorted(permissions or NORMAL_CLASSES)),
            (),
        )
        if not extra
        else replace(obs(t, permissions=permissions, vc=vc, ratio=ratio), **extra)
    )


def advance(machine, snapshot):
    _, _, _, transition, gate = machine.inspect(snapshot)
    if transition and gate.accepted:
        machine.commit(
            transition, gate, snapshot.second, gate.expected_permissions or snapshot.permissions
        )
    return transition, gate


def active_machine(policy):
    machine = LaneMachine(LaneSafetyGate(NORMAL_CLASSES, policy), policy)
    advance(machine, obs(60))
    advance(machine, obs(240))
    advance(machine, obs(241))
    assert machine.state == ACTIVE
    return machine


def test_policy_versions_and_minimum_warning(plan):
    a = Policy.from_plan(plan, REG)
    b = Policy.from_plan(plan, "DPLA_RESEARCH_REFERENCE_V1_RATIO_HELD")
    assert a.off_mode == "OR_HELD" and b.off_mode == "RATIO_HELD"
    with pytest.raises(ValueError, match="invalid_synthetic_research"):
        replace(a, settings=a.settings | {"warning_s": 179})
    with pytest.raises(ValueError, match="unsupported_sensitivity"):
        Policy.from_plan(plan, REG, {"off_hold_s": 10})


def test_network_geometry_eligible_and_regeneration(network, plan, tmp_path):
    geo, tls = audit(network, plan["reference"])
    other, _ = build(tmp_path / "copy")
    assert geo == other
    assert tls["eligible"] == ["j1", "j2"]
    assert geo.length_m > 240 and geo.storage_veh_proxy == 32
    assert geo.direction == "eastbound" and geo.entry_indices and geo.via_lanes
    with pytest.raises(ValueError, match="insufficient_lane_count"):
        audit(network, plan["reference"] | {"lanes_each_direction_min": 4})


@pytest.mark.parametrize(
    "malformation, expected",
    [
        ("direction", "invalid_direction"),
        ("geometry", "invalid_managed_geometry"),
    ],
)
def test_static_geometry_fault_detected(network, plan, tmp_path, malformation, expected):
    import shutil
    from xml.etree import ElementTree as ET

    from scripts.prepare_network import sha256
    from services.dpla.network import xml

    folder = tmp_path / "fault"
    shutil.copytree(network, folder)
    path = folder / "network.net.xml"
    doc = ET.parse(path).getroot()
    edge = doc.find("./edge[@id='main_w']")
    if malformation == "direction":
        edge.set("from", "j1")
    else:
        doc.find("./edge[@id='main_e']/lane[@id='main_e_2']").set("shape", "560,180 319,180")
    xml(path, doc)
    meta = load_json(folder / MANIFEST)
    meta["network_sha256"] = meta["files"][path.name] = sha256(path)
    (folder / MANIFEST).write_text(json.dumps(meta), encoding="utf-8")
    with pytest.raises(ValueError, match=expected):
        audit(folder, plan["reference"])


def test_person_flow_denominator_includes_unclassified_and_deduplicates():
    oracle = PersonFlow(120)
    rows = {"bus": {"occupancy": 24}, "moto": {"occupancy": 1}, "car": {"occupancy": 3}}
    levels = {"bus": "P2", "moto": None, "car": "P3"}
    oracle.push(1, ("bus", "bus", "moto", "car"), rows, levels)
    oracle.push(2, ("bus",), rows, levels)
    flow = oracle.measure(60, 900)
    assert flow.vehicles == 3 and flow.people == 28
    assert flow.priority_ratio == pytest.approx(24 / 28) and flow.unresolved_people == 1
    oracle.push(61, ("unknown",), rows, levels)
    assert oracle.measure(61, 900).priority_ratio is None
    oracle.push(181, (), rows, levels)
    assert oracle.measure(181, 900).people == 0


def test_forecast_uses_published_900_second_window(policy):
    model = Predictor((0, 2, 90, 600, 960, 961))
    assert model.estimate(62, policy.settings, True) == (60, 12)
    assert model.estimate(62, policy.settings, False) == (None, None)


@pytest.mark.parametrize(
    "updates, reason",
    [
        ({"capacity_veh_h": None}, "CAPACITY_UNKNOWN"),
        ({"predicted_at_s": 0}, "FORECAST_UNAVAILABLE"),
        ({"predicted_veh_h": 0.85 * 1050}, "V_C_BELOW_TRIGGER"),
        ({"data_second": 115}, "OBSERVATION_STALE"),
        ({"detectors_valid": False}, "DETECTOR_MISSING"),
        ({"signal_valid": False}, "SIGNAL_MISMATCH"),
        ({"hazard": "INCIDENT"}, "INCIDENT"),
    ],
)
def test_data_trigger_gates(policy, updates, reason):
    assert trigger(obs(120, **updates), policy)[2] == reason


def test_person_ratio_threshold_inclusive_vc_exclusive(policy):
    assert trigger(obs(120, ratio=0.12), policy)[0]
    assert not trigger(obs(120, ratio=0.1199), policy)[0]


def test_warning_gate_and_wait_for_empty_and_red(policy):
    m = LaneMachine(LaneSafetyGate(NORMAL_CLASSES, policy), policy)
    advance(m, obs(60))
    advance(m, obs(239))
    assert m.state == PRE and m.countdown(239) == 1
    advance(m, obs(240))
    assert m.state == CLEAR
    _, bad = advance(m, obs(241, occupants=("synthetic-vehicle",)))
    assert bad.reason == "LANE_OR_CONNECTOR_OCCUPIED"
    _, bad = advance(m, obs(242, connector_occupants=("synthetic-connector",)))
    assert bad.reason == "LANE_OR_CONNECTOR_OCCUPIED"
    _, bad = advance(m, obs(243, entry_red=False))
    assert bad.reason == "ENTRY_MOVEMENT_NOT_RED"
    advance(m, obs(244))
    assert m.state == ACTIVE
    with pytest.raises(ValueError, match="nonmonotonic"):
        advance(m, obs(244))


def test_forbidden_and_readback_mismatch(policy):
    gate = LaneSafetyGate(NORMAL_CLASSES, policy)
    bad = gate.approve(NORMAL, Transition(ACTIVE, "bad", True), obs(10), 0, gate.baseline)
    assert not bad.accepted and bad.reason == "FORBIDDEN_TRANSITION"
    m = LaneMachine(gate, policy)
    advance(m, obs(60))
    advance(m, obs(240))
    _, _, _, proposal, verdict = m.inspect(obs(241))
    assert verdict.accepted
    with pytest.raises(ValueError, match="confirmation_failed"):
        m.commit(proposal, verdict, 241, gate.baseline)
    assert m.state == CLEAR


def test_clearing_timeout_never_removes_vehicle(policy):
    m = LaneMachine(LaneSafetyGate(NORMAL_CLASSES, policy), policy)
    advance(m, obs(60))
    advance(m, obs(240))
    proposed, gate = advance(m, obs(335, occupants=("vehicle-still-there",)))
    assert proposed.reason == "CLEARING_TIMEOUT" and gate.accepted and m.state == NORMAL
    assert m.permissions == m.gate.baseline


def test_warning_cancels_if_incident(policy):
    m = LaneMachine(LaneSafetyGate(NORMAL_CLASSES, policy), policy)
    advance(m, obs(60))
    proposed, _ = advance(m, obs(61, hazard="INCIDENT"))
    assert proposed.reason == "INCIDENT" and m.state == NORMAL


def test_off_variants_and_safe_return(policy, plan):
    m = active_machine(policy)
    perms = m.gate.restricted
    advance(m, obs(242, permissions=perms, vc=0.6))
    advance(m, obs(841, permissions=perms, vc=0.6))
    assert m.state == ACTIVE
    advance(m, obs(842, permissions=perms, vc=0.6))
    assert m.state == DEACT and m.countdown(842) == 180
    advance(m, obs(1022, permissions=perms))
    assert m.state == RETURN
    _, denied = advance(m, obs(1023, permissions=perms, occupants=("bus",)))
    assert not denied.accepted and m.permissions == perms
    advance(m, obs(1024, permissions=perms))
    assert m.permissions == m.gate.baseline and m.state == NORMAL
    alternative = active_machine(Policy.from_plan(plan, "DPLA_RESEARCH_REFERENCE_V1_RATIO_HELD"))
    advance(alternative, obs(242, permissions=alternative.gate.restricted, vc=0.6))
    assert alternative.state == DEACT


def test_fallback_rewarn_or_aborts(policy):
    m = active_machine(policy)
    perms = m.gate.restricted
    advance(m, obs(242, permissions=perms, hazard="INCIDENT"))
    assert m.state == FALLBACK and m.permissions == perms
    advance(m, obs(260, permissions=perms))
    assert m.state == DEACT and m.countdown(260) == 180
    other = active_machine(policy)
    advance(other, obs(242, permissions=perms, hazard="INCIDENT"))
    advance(other, obs(642, permissions=perms, hazard="INCIDENT"))
    assert other.state == ABORT and other.permissions == perms


@pytest.mark.parametrize("issue", ["incompatible", "permission"])
def test_unexpected_actual_state_aborts_active_lane(policy, issue):
    m = active_machine(policy)
    perms = m.gate.restricted
    row = (
        obs(242, permissions=perms, incompatible=("car",)) if issue == "incompatible" else obs(242)
    )
    p, v = advance(m, row)
    assert p.next_state == ABORT and v.accepted and m.state == ABORT


def test_synthetic_cms_claims_scope_and_determinism(network, plan):
    opts = selected_options(plan)
    graph = RouteGraph(network / "network.net.xml", network / "route-guards.json", NETWORK)
    base = original(plan, 94101, opts)
    assert base == original(plan, 94101, opts) and base != original(plan, 94102, opts)
    from services.dpla.demand import VEHICLES

    planned = optimize(base, graph, plan, load_json(VEHICLES)["types"])
    matching, features = classify(base, planned, plan, opts)
    assert set(matching) == set(features) == {r["id"] for r in base}
    assert any(x["p0"] for x in features.values())
    assert any(
        x["reference_version"] == "dpla-lab-preregistered-speed-profile-v1"
        for x in planned.values()
    )
    for fault in ("missing_claims", "expired_claims", "claim_conflict"):
        _, test = classify(base, planned, plan, opts | {"fault": fault})
        assert not any(x["p0"] for x in test.values())


def test_live_sumo_managed_write_readback_and_no_trip_losses(network, plan, tmp_path):
    dest = tmp_path / "real-sumo"
    row = run_one(network, dest, plan, "S3-FIXTURE", 94101, selected_options(plan))
    assert row["status"] == "COMPLETED", row.get("error")
    assert row["kpi"]["activation_count"] == row["kpi"]["return_count"] == 1
    assert row["kpi"]["actual_incompatible_s"] == 0
    assert row["kpi"]["completed"] == row["scheduled"]
    assert row["route_changes"] and row["departure_changes"]
    trace = list(jsonlines(dest / "lane-timeline.jsonl"))
    active = next(record for record in trace if record["actual_state"] == ACTIVE)
    dashboard, citizen = egress(active, load_json(dest / "geometry.json"), [active], [])
    assert (
        dashboard["permission_status"] == "PRIORITY"
        and citizen["interaction_mode"] == "PASSIVE_DEMO"
    )
    assert "person_id" not in json.dumps(dashboard) and "occupants" not in json.dumps(citizen)
    with pytest.raises(ValueError, match="untrusted"):
        egress(
            active | {"network_version": "van-thanh-v2"}, load_json(dest / "geometry.json"), [], []
        )
    for record in trace:
        if (
            record["previous_state"] != record["actual_state"]
            and record["actual_state"] in (ACTIVE, NORMAL)
            and record["safety_gate"]["expected_permissions"] is not None
        ):
            assert record["safety_gate"]["accepted"]
            assert (
                record["actual_permissions_after"] == record["safety_gate"]["expected_permissions"]
            )
            assert not record["actual"]["occupants"] and not record["actual"]["connector_occupants"]
            assert record["actual"]["entry_red"]
    assert verify(dest)["status"] == "COMPLETED"
    (dest / "trips.csv").write_text("changed", encoding="utf-8")
    with pytest.raises(ValueError, match="checksum"):
        verify(dest)
