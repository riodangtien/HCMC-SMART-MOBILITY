"""Project explicitly allowed fields from verified simulation records into v1 events."""

from collections import Counter

import sumolib

from services.unified.classification import current_state
from services.unified.common import lines, read
from services.unified.contracts import forecast_error


def rows(folder, name):
    path = folder / name
    if path.is_file():
        yield from lines(path)


def first(mapping, *keys):
    return next((mapping[key] for key in keys if mapping.get(key) is not None), None)


def kpi_summary_payload(k, steps):
    """Shared kpi_summary payload. Vehicle delay falls back to SUMO timeLoss of completed trips
    (S0/S1 on V2) and names its basis, so different definitions are never mixed silently."""
    vehicle = first(k, "vehicle_delay_all_lower_bound_s", "vehicle_delay_s")
    basis = "ALL_TRIPS_LOWER_BOUND" if vehicle is not None else None
    if vehicle is None and k.get("total_time_loss_s") is not None:
        vehicle, basis = k["total_time_loss_s"], "SUMO_TIME_LOSS_COMPLETED"
    return {
        "scheduled": first(k, "scheduled_vehicles", "scheduled", "n_scheduled", "trips"),
        "completed": first(k, "completed_vehicles", "completed", "n_completed"),
        "steps": steps,
        "vehicle_delay_s": vehicle,
        "vehicle_delay_basis": basis,
        "person_delay_person_s": first(
            k,
            "person_delay_all_lower_bound_person_s",
            "person_delay_lower_bound_s",
            "person_delay_s",
        ),
    }


def kpi_data(folder, manifest):
    for name in ("routing-kpi.json", "kpi.json"):
        if (folder / name).is_file():
            value = read(folder / name)
            return value[0] if isinstance(value, list) and len(value) == 1 else value
    return manifest.get("kpi") or {}


def snapshots(folder, store):
    for row in rows(folder, "snapshots.jsonl"):
        time = row["sim_time_s"]
        for item in row["entities"]:
            eid = item["entity_id"]
            if item["entity_type"] == "traffic_light":
                store.emit(
                    "signal_state",
                    {"signal_id": eid, "actual_state": item["traffic_light_state"]},
                    time,
                    "SUMO",
                )
            elif eid.startswith(("veh-", "syn-trip-")):
                fields = (
                    "entity_id",
                    "x_m",
                    "y_m",
                    "heading_deg",
                    "speed_mps",
                    "edge_id",
                    "lane_id",
                    "vehicle_class",
                )
                store.emit("vehicle_snapshot", {key: item.get(key) for key in fields}, time, "SUMO")
    path = folder / "unity-replay.json"
    if not path.is_file():
        return
    for frame in read(path)["frames"]:
        time = frame["time_s"]
        for signal, actual in frame["signal"].items():
            store.emit("signal_state", {"signal_id": signal, "actual_state": actual}, time, "SUMO")
        for vehicle in frame["vehicles"]:
            store.emit(
                "vehicle_snapshot",
                {
                    "entity_id": None,
                    "x_m": vehicle["x_m"],
                    "y_m": vehicle["y_m"],
                    "heading_deg": None,
                    "speed_mps": None,
                    "edge_id": None,
                    "lane_id": frame["lane"],
                    "vehicle_class": vehicle["category"],
                },
                time,
                "SUMO",
            )


def dpla(folder, store):
    for row in rows(folder, "lane-timeline.jsonl"):
        actual = row.get("actual") or {}
        time = row["time_s"]
        if time % 30 and row.get("previous_state") == row.get("actual_state"):
            continue
        verified = bool(actual) and row.get("current_permissions_verified", True)
        store.emit(
            "lane_snapshot",
            {
                "lane_id": row.get("lane_id"),
                "state": row.get("actual_state"),
                "observed": verified,
                "occupants": len(actual["occupants"]) if verified else None,
                "warning_remaining_s": row.get("warning_remaining_s"),
            },
            time,
            "SUMO",
        )
        store.emit(
            "dpla_state",
            {
                "lane_id": row.get("lane_id"),
                "state": row.get("actual_state"),
                "verified": verified,
                "estimator_source": row.get("forecast_source"),
            },
            time,
            "RESEARCH_RULE",
        )
        if row.get("previous_state") != row.get("actual_state"):
            store.emit(
                "controller_decision",
                {
                    "controller": "DPLA",
                    "action": row.get("proposed_state"),
                    "reason": row.get("reason"),
                },
                time,
                "RESEARCH_RULE",
            )


def forecasting(folder, store, manifest, bundle, plan):
    if not (folder / "observation-minutes.jsonl").is_file():
        return
    net = sumolib.net.readNet(str(bundle / "network.net.xml"))
    for minute in rows(folder, "observation-minutes.jsonl"):
        for edge, speed in minute["speeds"].items():
            limit = net.getEdge(edge).getSpeed()
            state = current_state(speed, limit, plan["classification"])
            store.emit(
                "traffic_classification",
                {
                    "edge_id": edge,
                    "label": state.traffic_state_label,
                    "speed_ratio": speed / limit if speed is not None and limit > 0 else None,
                    "visual_severity": state.visual_severity_token,
                },
                minute["time_s"],
                "RESEARCH_RULE",
                quality="DEGRADED" if state.traffic_state_label == "UNKNOWN" else None,
            )
    for frame in rows(folder, "routing-forecasts.jsonl"):
        time, horizon = frame["time_s"], frame["horizon_s"]
        if manifest.get("model_version") is None:
            continue
        clock_error = forecast_error(
            store.network_sha256,
            manifest["network_sha256"],
            horizon,
            time,
            time,
            time,
            time + horizon,
        )
        for edge, item in frame["edges"].items():
            supported = bool(item["supported"]) and clock_error is None
            store.emit(
                "forecast_prediction",
                {
                    "edge_id": edge,
                    "speed_mps": item["speed_mps"] if supported else None,
                    "feature_end_s": time,
                    "issued_at_s": time,
                    "horizon_s": horizon,
                    "target_s": time + horizon,
                    "supported": supported,
                },
                time,
                "RESEARCH_MODEL",
                quality=None if supported else "UNAVAILABLE",
                model=manifest["model_version"],
                error=clock_error or (None if supported else item.get("reason")),
            )


def recommendations(folder, store):
    for row in rows(folder, "route-events.jsonl"):
        if row["kind"] != "update_eta":
            continue
        t = row["time_s"]
        eta = row.get("arrival_estimate_s")
        store.emit(
            "routing_recommendation",
            {
                "recommendation": row.get("reason"),
                "current_edge": row.get("current_edge"),
                "destination_edge": row.get("destination"),
                "eta_s": eta - t if eta is not None else None,
            },
            t,
            "RESEARCH_RULE",
        )
    for row in rows(folder, "schedule-decisions.jsonl"):
        original, selected = row.get("original_s"), row.get("applied_departure_s")
        store.emit(
            "departure_recommendation",
            {
                "original_depart_s": original,
                "recommended_depart_s": selected,
                "recommended_offset_s": selected - original if selected is not None else None,
            },
            None,
            "RESEARCH_RULE",
        )
    path = folder / "routing-and-departure.json"
    if path.is_file():
        records = read(path)
        if records and "status" not in records:
            changes = sum(
                row["recommended_departure_s"] != row["departure_s"] for row in records.values()
            )
            store.emit(
                "departure_recommendation", {"planned_changes": changes}, None, "RESEARCH_RULE"
            )
    path = folder / "cms-trace.json"
    if path.is_file():
        records = read(path)
        if records and "status" not in records:
            for tier, count in Counter(row.get("tier") for row in records.values()).items():
                store.emit(
                    "cms_research_result",
                    {
                        "level": str(tier) if tier is not None else None,
                        "count": count,
                        "research_only": True,
                    },
                    None,
                    "RESEARCH_RULE",
                )


def publish(folder, store, manifest, bundle, plan):
    snapshots(folder, store)
    dpla(folder, store)
    forecasting(folder, store, manifest, bundle, plan)
    recommendations(folder, store)
    k = kpi_data(folder, manifest)
    store.emit(
        "kpi_summary", kpi_summary_payload(k, manifest.get("steps")), manifest.get("steps"), "SUMO"
    )
