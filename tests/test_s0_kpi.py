import pandas as pd
import pytest

from services.simulation.demand import STEP_S, allocate, load_inputs
from services.simulation.features import chronological_plan
from services.simulation.kpi import (
    cohort_summary,
    export_frame,
    metric,
    network_summary,
    trip_table,
    verify_export,
)


def test_incomplete_trips_keep_full_cohort(tmp_path):
    schedule = tmp_path / "routes.xml"
    schedule.write_text(
        '<routes><vehicle id="done" type="car" depart="0"/>'
        '<vehicle id="active" type="bus" depart="2"/>'
        '<vehicle id="missing" type="motorcycle" depart="30"/></routes>'
    )
    trips = tmp_path / "tripinfo.xml"
    trips.write_text(
        '<tripinfos><tripinfo id="done" depart="3" arrival="25" duration="22" '
        'waitingTime="4" timeLoss="5"/><tripinfo id="active" depart="5" '
        'arrival="-1" duration="45" waitingTime="8" timeLoss="10"/></tripinfos>'
    )
    frame = trip_table(schedule, trips, stop_s=50)
    actual = cohort_summary(frame)
    assert actual["scheduled_vehicles"] == 3
    assert actual["completed_vehicles"] == 1
    assert actual["unfinished_vehicles"] == 2
    assert actual["never_departed_vehicles"] == 1
    assert actual["completion_rate"] == pytest.approx(1 / 3)
    assert actual["duration_mean_s"] == actual["duration_median_s"] == 22
    assert actual["duration_p95_s"] == 22
    assert actual["mean_all_scheduled_system_time_lower_bound_s"] == 31
    assert actual["total_time_loss_s"] == 15
    assert actual["total_waiting_vehicle_s"] == 12
    export_frame(tmp_path, "trips", frame)
    verify_export(tmp_path, "trips")


def test_trip_percentile_and_buffer_time():
    frame = pd.DataFrame(
        {
            "completed": [True, True, True],
            "departure_s": [0, 0, 0],
            "duration_s": [10, 20, 30],
            "system_time_lower_bound_s": [10, 20, 30],
            "time_loss_s": [0, 0, 0],
            "waiting_s": [0, 0, 0],
        }
    )
    kpi = cohort_summary(frame)
    assert kpi["duration_p95_s"] == pytest.approx(29)
    assert kpi["buffer_time_index"] == pytest.approx(0.45)


def test_network_kpi_weighting_and_missing_denominators():
    edge = pd.DataFrame(
        {
            "speed_mps": [5.0, 15.0, None],
            "vehicle_seconds": [10.0, 30.0, 0.0],
            "density_veh_km": [2.0, 10.0, 0.0],
            "left_veh": [2, 3, 0],
        }
    )
    queue = pd.DataFrame({"queue_max_m": [3.0, 9.0], "halt_vehicle_s": [12.0, 5.0]})
    kpi = network_summary(edge, queue, {"teleport_starts": 2, "collision_vehicle_involvements": 1})
    assert kpi["network_speed_mps"] == 12.5
    assert kpi["mean_active_edge_interval_density_veh_km"] == 6
    assert kpi["internal_crossings_proxy_veh"] == 5
    assert kpi["queue_max_m"] == 9
    assert kpi["junction_area_halt_vehicle_s"] == 17
    assert kpi["teleport_starts"] == 2
    assert kpi["collision_vehicle_involvements"] == 1
    assert kpi["travel_time_index"] is kpi["v_by_c"] is None
    assert metric("-1") is metric("nan") is metric(None) is None


def test_vehicle_models_and_allocations():
    types, config = load_inputs()
    assert set(types) == {"motorcycle", "car", "bus", "ambulance"}
    for total in config["load_steps"]:
        counts = allocate(total, list(config["default_vehicle_weights"].values()))
        assert sum(counts) == total and min(counts) > 0
    assert all(vehicle["tau"] >= STEP_S for vehicle in types.values())
    assert types["bus"]["length"] > types["car"]["length"]
    assert types["ambulance"]["vClass"] == "emergency"
    with pytest.raises(ValueError):
        allocate(100, [1, -1])


def test_time_split_enforces_horizon_embargo():
    plan = chronological_plan(list(range(60, 5401, 60)), 300)
    assert plan["status"] == "READY_FOR_SPLIT"
    partitions = plan["partitions"]
    assert partitions["train"]["end_s"] + 300 < partitions["validation"]["start_s"]
    assert partitions["validation"]["end_s"] + 300 < partitions["test"]["start_s"]
    assert partitions["test"]["end_s"] + 300 <= 5400
    assert chronological_plan(list(range(60, 1501, 60)), 900)["status"] == "INSUFFICIENT_HORIZON"
