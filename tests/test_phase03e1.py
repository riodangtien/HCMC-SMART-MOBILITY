import json
from dataclasses import replace

import pytest

from scripts.phase03e1_fixture import build
from scripts.run_phase03e1 import FIXTURE, PLAN, load_graph, verify
from services.routing.engine import Observation, Prediction, Query, RouteEngine
from services.routing.eta import evaluate
from services.routing.traci_adapter import can_apply, cohort, merge_prefix

DIRECT = ("origin", "short-in", "short-out", "exit")
LONG = ("origin", "long-in", "long-out", "exit")


@pytest.fixture(scope="module")
def data(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("routing") / "fixture"
    build(tmp)
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    graph = load_graph(tmp, FIXTURE, plan)
    return graph, RouteEngine(graph, {"car": 16}, plan["policy"], "trusted-test-registry")


def query(graph, policy="R2"):
    return Query(
        "synthetic",
        "origin",
        "exit",
        120,
        "car",
        policy,
        graph.version,
        graph.sha,
        120,
        "trusted-test-registry",
        ("road",),
        1.8,
        "SYNTHETIC",
    )


def test_shortest_distance_and_astar_agree(data):
    graph, _ = data
    a = graph.candidates("origin", "exit", "passenger", graph.length, k=5)
    b = graph.candidates("origin", "exit", "passenger", graph.length, k=5, astar=False)
    assert a == b == [DIRECT, LONG]


def test_one_way_illegal_turn_and_class(data):
    graph, _ = data
    assert graph.validate(tuple(reversed(DIRECT)), "passenger") == "illegal_turn_or_current_lane"
    assert graph.validate(("origin", "cross-in"), "passenger") == "illegal_turn_or_current_lane"
    assert graph.validate(DIRECT, "pedestrian") == "edge_or_class_not_allowed"
    assert graph.validate(("origin", "short-in", "origin"), "passenger") == "route_empty_or_loop"


def test_negative_cost_and_wrong_network(data):
    graph, router = data
    with pytest.raises(ValueError, match="invalid_edge_cost"):
        graph.candidates("origin", "exit", "passenger", {**graph.length, "short-in": -1})
    with pytest.raises(ValueError, match="graph_version_mismatch"):
        router.recommend(replace(query(graph), network_version="wrong"))
    with pytest.raises(ValueError, match="invalid_routing_query"):
        router.recommend(replace(query(graph), max_detour=float("nan")))


def test_single_route_and_unreachable(data):
    graph, router = data
    closed = Observation(120, graph.sha, {}, frozenset({"short-in"}))
    result = router.recommend(query(graph), closed)
    assert [tuple(r["edges"]) for r in result["routes"]] == [LONG]
    assert result["options"]["reliable"]["status"] == "BLOCKED"
    assert result["options"]["greenest"]["route_id"] == result["options"]["fastest"]["route_id"]
    assert (
        router.recommend(query(graph), replace(closed, closed=frozenset({"short-in", "long-in"})))[
            "status"
        ]
        == "UNREACHABLE"
    )


def test_zero_stale_missing_and_forecast_wrong(data):
    graph, router = data
    observed = Observation(120, graph.sha, {"short-in": 0, "short-out": 2})
    costs, _ = router.costs(query(graph), observed)
    assert costs["short-in"].source == "observed_stopped_proxy"
    assert costs["short-in"].seconds > router.freeflow("short-in", "car")
    assert costs["long-in"].source == "freeflow"
    assert router.recommend(query(graph), observed)["routes"][0]["edges"] == list(LONG)
    stale = replace(query(graph), departure_s=181)
    assert router.costs(stale, observed)[0]["short-in"].source == "freeflow"
    r3 = query(graph, "R3")
    wrong = Prediction(
        120,
        "not-this-graph",
        "trusted-test-registry",
        "phase03c-histgb-closed-minute",
        300,
        {"short-out": {"speed_mps": 13, "supported": True}},
    )
    assert router.costs(r3, observed, wrong)[0]["short-out"].source == "observed"
    horizon_mismatch = replace(wrong, graph_sha256=graph.sha, horizon_s=900)
    assert (
        router.costs(r3, observed, horizon_mismatch)[0]["short-out"].reason
        == "forecast_horizon_mismatch"
    )
    test_prediction = replace(wrong, graph_sha256=graph.sha)
    assert router.costs(r3, observed, test_prediction)[0]["short-out"].source == "histgb"
    assert (
        router.costs(r3, observed, replace(test_prediction, as_of_s=130))[0]["short-out"].source
        == "observed"
    )
    assert (
        router.costs(r3, observed, replace(test_prediction, schema="other"))[0]["short-out"].source
        == "observed"
    )
    ood = replace(
        test_prediction,
        records={
            "short-out": {"speed_mps": 13, "supported": False, "reason": "distribution_shift"}
        },
    )
    assert router.costs(r3, observed, ood)[0]["short-out"].reason == "distribution_shift"


def test_forecast_wrong_but_in_domain_can_make_proxy_worse(data):
    graph, router = data
    current = Observation(120, graph.sha, {"short-in": 1.3})
    rival = Prediction(
        120,
        graph.sha,
        "trusted-test-registry",
        "phase03c-histgb-closed-minute",
        300,
        {"short-in": {"speed_mps": 13.8, "supported": True}},
    )
    r2 = router.recommend(query(graph), current)["routes"][0]
    r3 = router.recommend(query(graph, "R3"), current, rival)["routes"][0]
    assert r2["edges"] == list(LONG)
    assert r3["edges"] == list(DIRECT)
    # Deliberately wrong prediction in this fault test remains falsifiable.
    assert router.costs(query(graph), current)[0]["short-in"].seconds > r3["eta_s"]


def test_eta_includes_incomplete_denominator():
    out = evaluate(
        [
            {"completed": True, "eta_issued": True, "eta_error_s": -3},
            {"completed": True, "eta_issued": True, "eta_error_s": 4},
            {"completed": False, "eta_issued": True, "eta_error_s": None},
            {"completed": False, "eta_issued": False, "eta_error_s": None},
        ]
    )
    assert out["coverage"] == out["completion_rate"] == 0.5
    assert out["mae_s"] == 3.5 and out["bias_s"] == 0.5 and out["calibration"] is None


def test_participation_monotone_and_compliance_independent():
    ids = [f"v{i}" for i in range(100)]
    low = {key for key in ids if cohort(1, key, 0.25, 0.5)[0]}
    high = {key for key in ids if cohort(1, key, 0.75, 0.5)[0]}
    assert low < high
    assert all(cohort(1, key, 0.25, 0.5)[1] == cohort(1, key, 0.75, 0.5)[1] for key in ids)
    assert cohort(1, "test", 0, 1) == (False, True)


class Vehicle:
    def getRoute(self, _):
        return DIRECT

    def getRouteIndex(self, _):
        return 0

    def getLaneID(self, _):
        return "origin_0"

    def getRoadID(self, _):
        return "origin"

    def getStops(self, _):
        return ()

    def getLanePosition(self, _):
        return 20.0


def test_reroute_safety_guards(data):
    graph, _ = data
    config = {"cooldown_s": 90, "max_successful_updates": 2}
    v = Vehicle()
    assert can_apply(v, "x", LONG, graph, "passenger", 100, 0, [], config, frozenset(), ()) is None
    assert (
        can_apply(v, "x", LONG, graph, "passenger", 31, 0, [], config, frozenset(), ())
        == "cooldown"
    )
    assert (
        can_apply(v, "x", LONG, graph, "passenger", 100, 0, [LONG], config, frozenset(), ())
        == "oscillation_protected"
    )
    assert (
        can_apply(v, "x", LONG[:-1], graph, "passenger", 100, 0, [], config, frozenset(), ())
        == "destination_changed"
    )
    assert (
        can_apply(v, "x", LONG, graph, "passenger", 100, 0, [], config, frozenset({"long-in"}), ())
        == "closed_edge"
    )
    v.getStops = lambda _: ("planned-stop",)
    assert (
        can_apply(v, "x", LONG, graph, "passenger", 100, 0, [], config, frozenset(), ())
        == "scheduled_stop_protected"
    )
    assert merge_prefix(("a", "b"), ("b", "c")) == ("a", "b", "c")
    assert merge_prefix(("a", "b"), ("a", "b", "c")) == ("a", "b", "c")


def test_via_way_restriction_and_class_permission(tmp_path):
    tmp = tmp_path / "fixture"
    build(tmp)
    guards = tmp / "route-guards.json"
    guards.write_text(
        json.dumps(
            {
                "restrictions": [
                    {
                        "from_way": "origin",
                        "via_node": None,
                        "via_ways": ["short-in"],
                        "to_way": "short-out",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    graph = load_graph(tmp, FIXTURE, plan)
    assert graph.validate(DIRECT, "passenger") == "via_way_restriction"
    assert graph.candidates("origin", "exit", "passenger", graph.length, k=5) == [LONG]
    net = tmp / "network.net.xml"
    source = net.read_text(encoding="utf-8").replace(
        'id="long-in_0"', 'id="long-in_0" allow="motorcycle"'
    )
    net.write_text(source, encoding="utf-8")
    graph = load_graph(tmp, FIXTURE, plan)
    assert graph.validate(LONG, "passenger") == "edge_or_class_not_allowed"
    assert graph.validate(LONG, "motorcycle") is None


def test_replay_backward_and_tamper(tmp_path):
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"schema_version": 2, "run_id": "legacy"}), encoding="utf-8")
    assert verify(tmp_path)["status"] == "LEGACY_READ_ONLY"
    manifest.write_text(
        json.dumps({"schema_version": 3, "run_id": "case", "streams": {"../escape": "bad"}}),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="replay_hash_mismatch"):
        verify(tmp_path)
