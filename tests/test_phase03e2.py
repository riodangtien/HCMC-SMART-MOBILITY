import json
from dataclasses import replace

import pytest

from scripts.phase03e1_fixture import build, demand
from scripts.run_phase03e2 import FIXTURE, PLAN, load_graph, verify
from services.departure.optimizer import DepartureQuery, Optimizer, Reference, candidates, penalties
from services.departure.schedule import adapt, check, peak, schedule
from services.departure.validation import calibrate, check_heldout
from services.routing.engine import Prediction

DIRECT = ("origin", "short-in", "short-out", "exit")
LONG = ("origin", "long-in", "long-out", "exit")


@pytest.fixture(scope="module")
def inputs(tmp_path_factory):
    folder = tmp_path_factory.mktemp("departure") / "fixture"
    build(folder)
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    graph = load_graph(folder, FIXTURE, plan)
    limits = {k: 13.89 for k in ("car", "motorcycle", "bus", "ambulance")}
    return graph, plan, limits, folder


def query(graph, mode="D3"):
    return DepartureQuery(
        "q",
        "v",
        "origin",
        "exit",
        "car",
        1800,
        1200,
        2400,
        1100,
        None,
        1.8,
        mode,
        True,
        True,
        graph.version,
        graph.sha,
        None,
        "SYNTHETIC",
    )


def model(inputs, include_future=True):
    graph, plan, limits, _ = inputs
    peak_speeds = {e: 10.0 for e in graph.edges}
    peak_speeds["short-in"] = 1.2
    faster = {e: 13.89 for e in graph.edges}
    ref = Reference(
        graph.sha,
        "snapshot",
        300,
        ("prior-1", "prior-2"),
        {
            "1800": peak_speeds,
            **({"2100": faster} if include_future else {}),
        },
    )
    return Optimizer(graph, limits, plan, ref)


def test_candidates_and_bounds(inputs):
    graph, plan, _, _ = inputs
    q = replace(query(graph), as_of_s=1600)
    assert candidates(q, plan["offsets_minutes"]) == [1800, 2100, 2400]
    assert candidates(replace(q, earliest_s=1800, latest_s=1800), plan["offsets_minutes"]) == [1800]
    with pytest.raises(ValueError, match="invalid_departure"):
        model(inputs).optimize(replace(q, as_of_s=1801), DIRECT)
    with pytest.raises(ValueError, match="invalid_departure"):
        model(inputs).optimize(replace(q, earliest_s=float("nan")), DIRECT)


def test_penalty_units(inputs):
    _, plan, _, _ = inputs
    out = penalties(1500, 1800, 2000, 1900, 1000, 900, plan["weights"])
    assert out["schedule_penalty_s"] == 65
    assert out["arrival_late_s"] == 100
    assert out["detour_penalty_s"] == 0.2


def test_route_only_departure_only_joint(inputs):
    graph, _, _, _ = inputs
    router = model(inputs)
    r = router.optimize(query(graph, "D1"), DIRECT)
    d = router.optimize(query(graph, "D2"), DIRECT)
    j = router.optimize(query(graph), DIRECT)
    assert r["recommended_departure_s"] == 1800 and tuple(r["proposed_route"]) == LONG
    assert d["recommended_departure_s"] == 2100 and tuple(d["proposed_route"]) == DIRECT
    assert (
        j["status"] == "RECOMMEND"
        and j["estimated_generalized_benefit_s"] >= r["estimated_generalized_benefit_s"]
    )
    assert j["baseline_eta_s"] == 1800 + j["baseline"]["travel_s"]


def test_fixed_nonparticipant_missing_and_keep(inputs):
    graph, plan, limits, _ = inputs
    q = query(graph, "D2")
    a = model(inputs)
    assert (
        a.optimize(replace(q, earliest_s=1800, latest_s=1800), DIRECT)["status"] == "KEEP_ORIGINAL"
    )
    assert a.optimize(replace(q, consent=False), DIRECT)["reason"] == "not_opted_in"
    assert a.optimize(q, DIRECT, lambda _: False)["recommended_departure_s"] == 1800
    assert (
        Optimizer(graph, limits, plan).optimize(q, DIRECT)["reason"]
        == "insufficient_comparable_traffic"
    )
    assert model(inputs, False).optimize(q, DIRECT)["status"] == "KEEP_ORIGINAL"
    with pytest.raises(ValueError, match="graph_identity_mismatch"):
        a.optimize(replace(q, network_sha256="other"), DIRECT)


def test_future_forecast_not_used_on_fixture(inputs):
    graph, plan, limits, _ = inputs
    forecast = Prediction(
        1500,
        graph.sha,
        plan["histgb_registry"],
        "phase03c-histgb-closed-minute",
        300,
        {"short-in": {"supported": True, "speed_mps": 13}},
    )
    planner = Optimizer(graph, limits, plan, forecast=forecast)
    q = replace(query(graph, "D4"), forecast_version=plan["histgb_registry"], as_of_s=1500)
    assert planner.forecast_gate(q, 1800) == "IDENTITY_MISMATCH"
    assert planner.optimize(q, DIRECT)["fallback"]
    network = graph.version
    graph.version = "van-thanh-v2"
    try:
        q = replace(q, network_version=graph.version)
        assert planner.forecast_gate(q, 1800) == "ELIGIBLE"
        assert planner.forecast_gate(replace(q, as_of_s=1499), 1800) == "STALE_OR_FUTURE"
        assert planner.forecast_gate(q, 2400) == "OUTSIDE_VERIFIED_H5"
        planner.forecast = replace(forecast, horizon_s=900)
        assert planner.forecast_gate(q, 1800) == "OUTSIDE_VERIFIED_H5"
        assert "histgb" not in planner.weights(q, 1800)[0]["short-in"].source
    finally:
        graph.version = network


def test_closed_and_route_lock(inputs):
    graph, plan, limits, _ = inputs
    planner = model(inputs)
    q = query(graph, "D1")
    assert planner.optimize(q, DIRECT, route_locked=True)["status"] == "KEEP_ORIGINAL"
    closed = Optimizer(graph, limits, plan, closed=frozenset({"short-in"}))
    assert closed.optimize(q, DIRECT)["reason"] == "original_path_closed"


def test_demand_cohort_and_deterministic_acceptance(tmp_path, inputs):
    graph, plan, _, folder = inputs
    demand(folder, tmp_path, 12, 81)
    before = tmp_path / "demand.rou.xml"
    root, _, vehicles = schedule(before)
    for v in vehicles.values():
        v.attrib["depart"] = "1800.00"
    from scripts.run_phase03e0 import xml

    xml(before, root)
    a = tmp_path / "a.xml"
    b = tmp_path / "b.xml"
    opt = model(inputs)
    decisions = adapt(before, a, tmp_path / "a.jsonl", opt, plan, "D1", 1, 0, 82)
    repeat = adapt(before, b, tmp_path / "b.jsonl", opt, plan, "D1", 1, 0, 82)
    assert a.read_bytes() == b.read_bytes()
    assert {(k, v["status"]) for k, v in decisions.items()} == {
        (k, v["status"]) for k, v in repeat.items()
    }
    assert any(v["status"] == "declined" for v in decisions.values())
    assert check(before, a, graph, decisions, "D1")["trips"] == 12
    a.write_text(
        a.read_text(encoding="utf-8").replace('id="v00000"', 'id="other"'), encoding="utf-8"
    )
    with pytest.raises(ValueError, match="trip_cohort_changed"):
        check(before, a, graph, decisions, "D1")


def test_secondary_peak():
    result = peak([0, 1, 2, 300, 600, 601, 1200], 300)
    assert result["peak_window"] == {"bin_s": 0, "count": 3}
    assert result["secondary_peak"] == {"bin_s": 600, "count": 2}


def test_censoring_calibration_and_legacy(tmp_path):
    weak = calibrate({"a": [1, 2], "b": [3]}, 0.9)
    assert weak["radius_s"] is None
    assert check_heldout(weak, {"c": [3]})["label_conditional_trip_coverage"] is None
    strong = calibrate({f"r{i}": [1, i] for i in range(9)}, 0.9)
    assert strong["radius_s"] == 8 and strong["width_s"] == 16
    assert (
        check_heldout(strong, {"x": [1, 9], "y": [0, 2]})["simultaneous_observed_run_coverage"]
        == 0.5
    )
    p = tmp_path / "manifest.json"
    p.write_text('{"run_id":"old","schema_version":3}', encoding="utf-8")
    assert verify(tmp_path)["status"] == "LEGACY_READ_ONLY"
    p.write_text('{"run_id":"new","schema_version":4,"streams":{"../x":"bad"}}', encoding="utf-8")
    with pytest.raises(ValueError, match="replay_hash_mismatch"):
        verify(tmp_path)
