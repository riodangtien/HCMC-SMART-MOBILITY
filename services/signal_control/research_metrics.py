"""Simulation KPI methods with explicit exposure and censoring."""

from math import isfinite


def positive(value):
    return value is not None and isfinite(value) and value > 0


def capacity_vc(vehicles, window_s, saturation_veh_h, green_s, cycle_s):
    """Scale flow and capacity to the same hour; unknown input remains null."""
    if (
        vehicles is None
        or not isfinite(vehicles)
        or vehicles < 0
        or not all(map(positive, (window_s, saturation_veh_h, green_s, cycle_s)))
        or green_s > cycle_s
    ):
        return {"volume_veh_h": None, "capacity_veh_h": None, "vc": None}
    volume = vehicles * 3600 / window_s
    capacity = saturation_veh_h * green_s / cycle_s
    return {"volume_veh_h": volume, "capacity_veh_h": capacity, "vc": volume / capacity}


def travel_time_index(travel_s, free_flow_s):
    if not positive(free_flow_s) or travel_s is None or not isfinite(travel_s) or travel_s < 0:
        return None
    return travel_s / free_flow_s


def delay_summary(trips, cutoff_s, occupancy, weights):
    """Use scheduled start and a route-level free-flow time; no imputation at cutoff."""
    by_class = {}
    for trip in trips:
        kind = trip["type"]
        group = by_class.setdefault(
            kind,
            {
                "scheduled": 0,
                "completed": 0,
                "unfinished": 0,
                "undeparted": 0,
                "vehicle_delay_s": 0.0,
                "person_delay_s": 0.0,
                "weighted_delay_s": 0.0,
                "weighted_person_delay_s": 0.0,
                "completed_travel_total_s": 0.0,
                "completed_tti_total": 0.0,
            },
        )
        arrived = trip["arrival_s"]
        complete = arrived is not None
        group["scheduled"] += 1
        group["completed" if complete else "unfinished" if trip["departed"] else "undeparted"] += 1
        exposure = max(0, (arrived if complete else cutoff_s) - trip["scheduled_s"])
        delay = max(0, exposure - trip["free_flow_s"])
        group["vehicle_delay_s"] += delay
        for key, factor in (
            ("person_delay_s", occupancy.get(kind)),
            ("weighted_delay_s", weights.get(kind)),
        ):
            group[key] = (
                group[key] + delay * factor if group[key] is not None and positive(factor) else None
            )
        people, weight = occupancy.get(kind), weights.get(kind)
        weighted_people = group["weighted_person_delay_s"]
        group["weighted_person_delay_s"] = (
            weighted_people + delay * people * weight
            if weighted_people is not None and positive(people) and positive(weight)
            else None
        )
        if complete:
            group["completed_travel_total_s"] += exposure
            group["completed_tti_total"] += travel_time_index(exposure, trip["free_flow_s"])
    completed = sum(g["completed"] for g in by_class.values())
    for g in by_class.values():
        n = g["completed"]
        g["mean_completed_s"] = g["completed_travel_total_s"] / n if n else None
        g["mean_completed_tti"] = g["completed_tti_total"] / n if n else None
    return {
        "scheduled": len(trips),
        "completed": completed,
        "mean_completed_s": sum(g["completed_travel_total_s"] for g in by_class.values())
        / completed
        if completed
        else None,
        "mean_completed_tti": sum(g["completed_tti_total"] for g in by_class.values()) / completed
        if completed
        else None,
        **{
            key: sum(g[key] for g in by_class.values())
            if all(g[key] is not None for g in by_class.values())
            else None
            for key in (
                "vehicle_delay_s",
                "person_delay_s",
                "weighted_delay_s",
                "weighted_person_delay_s",
            )
        },
        "by_class": by_class,
        "delay_bound": "all scheduled; cutoff-limited lower bound for right censored trips",
    }
