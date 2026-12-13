"""Aggregate research KPIs from SUMO records and the full scheduled cohort."""

import json
import math
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
import pandas as pd
import sumolib

CLASSES = ("motorcycle", "car", "bus", "ambulance")


def metric(value: str | None) -> float | None:
    if value is None:
        return None
    number = float(value)
    return number if math.isfinite(number) and number >= 0 else None


def trip_table(schedule: Path, output: Path, stop_s: int) -> pd.DataFrame:
    scheduled = ET.parse(schedule).getroot().findall("vehicle")
    records = {r.get("id"): r.attrib for r in ET.parse(output).getroot().findall("tripinfo")}
    if set(records) - {vehicle.get("id") for vehicle in scheduled}:
        raise ValueError("SUMO produced a trip outside the scheduled cohort.")
    rows = []
    for vehicle in scheduled:
        identifier = vehicle.attrib["id"]
        reported = records.get(identifier, {})
        departure = metric(reported.get("depart"))
        arrival = metric(reported.get("arrival"))
        planned = float(vehicle.attrib["depart"])
        completed = departure is not None and arrival is not None
        rows.append(
            {
                "vehicle_id": identifier,
                "vehicle_type": vehicle.attrib["type"],
                "schedule_s": planned,
                "departure_s": departure,
                "arrival_s": arrival,
                "completed": completed,
                "duration_s": metric(reported.get("duration")) if completed else None,
                "waiting_s": metric(reported.get("waitingTime")) if departure is not None else None,
                "time_loss_s": metric(reported.get("timeLoss")) if departure is not None else None,
                "system_time_lower_bound_s": max(0, (arrival if completed else stop_s) - planned),
            }
        )
    if not rows:
        raise ValueError("No scheduled vehicles in the demand file.")
    return pd.DataFrame(rows)


def edge_table(xml_path: Path) -> pd.DataFrame:
    columns = (
        "begin_s",
        "end_s",
        "edge_id",
        "vehicle_seconds",
        "speed_mps",
        "density_veh_km",
        "entered_veh",
        "left_veh",
        "arrived_veh",
        "waiting_vehicle_s",
    )
    rows = []
    for window in ET.parse(xml_path).getroot().findall("interval"):
        for edge in window.findall("edge"):
            rows.append(
                (
                    float(window.get("begin")),
                    float(window.get("end")),
                    edge.get("id"),
                    metric(edge.get("sampledSeconds")) or 0,
                    metric(edge.get("speed")),
                    metric(edge.get("density")),
                    int(edge.get("entered", 0)),
                    int(edge.get("left", 0)),
                    int(edge.get("arrived", 0)),
                    metric(edge.get("waitingTime")),
                )
            )
    return pd.DataFrame(rows, columns=columns)


def junction_tables(
    bundle: Path, output: Path, edges: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    net = sumolib.net.readNet(str(bundle / "network.net.xml"))
    all_rows = [(edge.getID(), edge.getToNode().getID()) for edge in net.getEdges()]
    edge_to_node = dict(all_rows)
    lanes_to_edge = {
        lane.getID(): edge.getID() for edge in net.getEdges() for lane in edge.getLanes()
    }
    queue_rows = []
    for item in ET.parse(output / "detector-aggregates.xml").getroot().findall("interval"):
        lane_id = item.get("id").removeprefix("q:")
        edge_id = lanes_to_edge[lane_id]
        queue_rows.append(
            (
                float(item.get("begin")),
                float(item.get("end")),
                edge_to_node[edge_id],
                edge_id,
                lane_id,
                metric(item.get("maxJamLengthInMeters")),
                metric(item.get("intervalHaltingDurationSum")),
            )
        )
    queues = pd.DataFrame(
        queue_rows,
        columns=(
            "begin_s",
            "end_s",
            "junction_id",
            "edge_id",
            "lane_id",
            "queue_max_m",
            "halt_vehicle_s",
        ),
    )
    junction = edges.assign(junction_id=edges["edge_id"].map(edge_to_node))
    junction = (
        junction.groupby(["begin_s", "end_s", "junction_id"], as_index=False)["left_veh"]
        .sum()
        .rename(columns={"left_veh": "crossing_proxy_veh"})
    )
    return queues, junction


def optional_mean(values: pd.Series) -> float | None:
    valid = values.dropna()
    return float(valid.mean()) if not valid.empty else None


def optional_sum(values: pd.Series) -> float | None:
    valid = values.dropna()
    return float(valid.sum()) if not valid.empty else None


def cohort_summary(trips: pd.DataFrame) -> dict:
    times = trips["duration_s"].dropna()
    completed = int(trips["completed"].sum())
    mean = optional_mean(times)
    p95 = None if times.empty else float(np.percentile(times, 95, method="linear"))
    size = len(trips)
    return {
        "scheduled_vehicles": size,
        "completed_vehicles": completed,
        "unfinished_vehicles": size - completed,
        "never_departed_vehicles": int(trips["departure_s"].isna().sum()),
        "completion_rate": (completed / size) if size else None,
        "duration_mean_s": mean,
        "duration_median_s": None if times.empty else float(times.median()),
        "duration_p95_s": p95,
        "buffer_time_index": (p95 - mean) / mean if mean and p95 is not None else None,
        "mean_all_scheduled_system_time_lower_bound_s": optional_mean(
            trips["system_time_lower_bound_s"]
        ),
        "total_time_loss_s": optional_sum(trips["time_loss_s"]),
        "total_waiting_vehicle_s": optional_sum(trips["waiting_s"]),
    }


def network_summary(edges: pd.DataFrame, queues: pd.DataFrame, events: dict) -> dict:
    samples = edges.dropna(subset=["speed_mps"])
    weights = samples["vehicle_seconds"].astype(float)
    speed = float(np.average(samples["speed_mps"], weights=weights)) if weights.sum() else None
    return {
        "network_speed_mps": speed,
        "mean_active_edge_interval_density_veh_km": optional_mean(
            edges.loc[edges["vehicle_seconds"] > 0, "density_veh_km"]
        ),
        "junction_area_halt_vehicle_s": optional_sum(queues["halt_vehicle_s"]),
        "queue_max_m": None
        if queues["queue_max_m"].dropna().empty
        else float(queues["queue_max_m"].max()),
        "internal_crossings_proxy_veh": int(edges["left_veh"].sum()),
        "teleport_starts": events["teleport_starts"],
        "collision_vehicle_involvements": events["collision_vehicle_involvements"],
        "travel_time_index": None,
        "v_by_c": None,
    }


def export_frame(output: Path, name: str, frame: pd.DataFrame) -> None:
    frame.to_csv(output / f"{name}.csv", index=False)
    frame.to_parquet(output / f"{name}.parquet", index=False)
    (output / f"{name}.json").write_text(
        frame.to_json(orient="records", force_ascii=False, double_precision=15) + "\n",
        encoding="utf-8",
    )


def export_results(
    bundle: Path, output: Path, stop_s: int, events: dict, series: list[dict]
) -> dict:
    trips = trip_table(output / "demand.rou.xml", output / "tripinfo.xml", stop_s)
    edges = edge_table(output / "edge-metrics.xml")
    queue, junction = junction_tables(bundle, output, edges)
    kpi = {**cohort_summary(trips), **network_summary(edges, queue, events)}
    by_type = pd.DataFrame(
        [
            {"vehicle_type": kind, **cohort_summary(trips.loc[trips.vehicle_type == kind])}
            for kind in CLASSES
        ]
    )
    for key, frame in {
        "kpi": pd.DataFrame([kpi]),
        "trips": trips,
        "vehicle-kpi": by_type,
        "edge-series": edges,
        "junction-series": junction,
        "queue-series": queue,
        "network-series": pd.DataFrame(series),
    }.items():
        export_frame(output, key, frame)
    return kpi


def verify_export(output: Path, name: str) -> None:
    from_parquet = pd.read_parquet(output / f"{name}.parquet")
    from_json = pd.DataFrame(
        json.loads((output / f"{name}.json").read_text(encoding="utf-8")),
        columns=from_parquet.columns,
    )
    string_columns = {
        key: str for key in from_parquet.select_dtypes(include=["str", "object"]).columns
    }
    from_csv = pd.read_csv(
        output / f"{name}.csv", dtype=string_columns, keep_default_na=False, na_values=[""]
    )
    for candidate in (from_json, from_csv):
        pd.testing.assert_frame_equal(
            from_parquet.astype(object).where(pd.notna(from_parquet), None),
            candidate.astype(object).where(pd.notna(candidate), None),
            check_dtype=False,
            check_exact=False,
            rtol=1e-9,
            atol=1e-8,
        )
