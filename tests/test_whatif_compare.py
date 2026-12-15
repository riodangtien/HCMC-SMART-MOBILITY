from services.backend.compare import comparable, flat


def test_comparable_pairs_routing_and_default_families():
    s0 = {"duration_mean_s": 120.0, "total_time_loss_s": 4330.0, "network_speed_mps": 12.0}
    s2 = {"mean_completed_s": 110.0, "vehicle_delay_s": 4000.0, "network_speed_mps": 12.04}
    rows = {r["metric"]: r for r in comparable(s0, s2)}
    travel = rows["mean_travel_time_s"]
    assert (travel["base"], travel["variant"]) == (120.0, 110.0)
    assert travel["status"] == "DEFINITION_CHECK_REQUIRED"
    assert round(travel["change_pct"], 3) == round(-10 / 120 * 100, 3)
    assert rows["vehicle_delay_s"]["status"] == "DEFINITION_CHECK_REQUIRED"
    assert rows["network_speed_mps"]["status"] == "COMPARABLE"
    assert "person_delay_person_s" not in rows


def test_comparable_reads_nested_fixture_kpi_and_marks_missing_side():
    base = {"kpi": {"mean_completed_travel_s": 91.2, "completion_rate": 1.0}, "flag": True}
    rows = {r["metric"]: r for r in comparable(base, {"completion_rate": 1.0})}
    assert rows["mean_travel_time_s"]["status"] == "UNAVAILABLE"
    assert rows["mean_travel_time_s"]["change_pct"] is None
    assert rows["completion_rate"]["status"] == "COMPARABLE"
    assert "flag" not in flat(base)
