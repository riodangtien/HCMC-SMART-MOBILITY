"""All scheduled trips, separate speed/queue and paired cohort metrics."""

from collections import Counter
from dataclasses import asdict
from statistics import mean

from services.cms.person_delay import Delay, paired_outcomes, quantile, summarize
from services.departure.optimizer import penalties
from services.dpla.fsm import ACTIVE, CLEAR, DEACT, FALLBACK, PRE, RETURN
from services.dpla.policy import PRIORITY


def trip_metrics(result, trips, planned, cutoff, plan, applied):
    rows, delays, costs = [], {}, {}
    final = cutoff if result["status"] == "COMPLETED" else result["observed_until_s"]
    weights = plan["demand"]["person_weights"]
    for key, t in trips.items():
        action = planned[key]
        scheduled = action["departure_s"] if applied else t["original_departure_s"]
        arrival = result["arrivals"].get(key)
        departed = result["departures"].get(key)
        # SUMO reports an event during the 1-second step following insertion.
        # A published slot beyond a failed cutoff never acquires artificial follow-up time.
        exposure_cutoff = max(scheduled, final)
        row = Delay(
            t["mode"],
            scheduled,
            departed,
            arrival,
            exposure_cutoff,
            t["freeflow_s"],
            t["occupancy"],
            "SYNTHETIC_ASSUMPTION",
            weights.get(t["mode"]),
        )
        delays[key] = row
        travel = arrival - departed if arrival is not None and departed is not None else None
        costs[key] = (
            row.lower_bound_s
            + penalties(
                scheduled,
                t["original_departure_s"],
                arrival,
                None,
                0,
                0,
                plan["optimizer"]["weights"],
            )["schedule_penalty_s"]
            if arrival is not None
            else None
        )
        rows.append(
            {
                "trip_id": key,
                "vehicle_class": t["mode"],
                "direction": t["corridor_group"],
                "route_group": "alternate"
                if any(x.startswith("alt") for x in (action["route"] if applied else t["route"]))
                else "nominal",
                "fixed": t["fixed"],
                "app": t["participates"],
                "response": t["response"],
                "priority": t["priority"],
                "completed": row.completed,
                "applied_departure_s": scheduled,
                "original_departure_s": t["original_departure_s"],
                "actual_departed_s": departed,
                "arrival_s": arrival,
                "occupancy": row.occupancy,
                "freeflow_s": row.freeflow_s,
                "observation_cutoff_s": final,
                "travel_time_completed_s": travel,
                "scheduled_elapsed_lower_bound_s": (
                    max(0, (arrival if arrival is not None else final) - scheduled)
                ),
                "delay_lower_bound_s": row.lower_bound_s,
                "generalized_delay_cost_s": costs[key],
            }
        )
    return rows, delays, costs


def groups(trips):
    output = {"all": list(trips)}
    for k, t in trips.items():
        tier = t["priority"]
        names = (
            f"vehicle/{t['mode']}",
            f"direction/{t['corridor_group']}",
            "priority/yes" if tier in PRIORITY else "priority/no_or_unresolved",
            "priority/unresolved" if tier is None else "priority/classified",
            f"app/{t['participates']}",
            f"schedule/{'fixed' if t['fixed'] else 'flexible'}",
            f"response/{t['response']}",
        )
        for name in names:
            output.setdefault(name, []).append(k)
    return output


def kpis(result, trip_rows, delays, samples, plan):
    metric = summarize(list(delays.values()))
    metric["mean_completed_travel_s"] = (
        mean(
            numeric for row in trip_rows if (numeric := row["travel_time_completed_s"]) is not None
        )
        if metric["completed"]
        else None
    )
    metric["mean_scheduled_elapsed_lower_bound_s"] = mean(
        row["scheduled_elapsed_lower_bound_s"] for row in trip_rows
    )
    seconds = len(samples)
    metric["network_speed_proxy_mps"] = (
        (
            sum(x["vehicle_metres_proxy"] for x in samples.values())
            / sum(x["vehicle_seconds"] for x in samples.values())
        )
        if any(x["vehicle_seconds"] for x in samples.values())
        else None
    )
    metric["throughput_veh_h"] = metric["completed"] * 3600 / seconds if seconds else None
    metric["throughput_people_h"] = (
        metric["observed_complete_person_count"] * 3600 / seconds if seconds else None
    )
    states = result["states"]
    transitions = [
        (row["previous_state"], row["actual_state"])
        for row in states
        if row["previous_state"] != row["actual_state"]
    ]
    state_time = Counter(s["actual_state"] for s in states)
    gate_results = Counter(row["safety_gate"]["reason"] for row in states if row["safety_gate"])
    metric.update(
        {
            "status": result["status"],
            "events": result["events"],
            "state_seconds": dict(state_time),
            "activation_count": sum(b == ACTIVE for a, b in transitions),
            "return_count": sum(a == RETURN and b == "NORMAL" for a, b in transitions),
            "activation_duration_s": state_time[ACTIVE]
            + state_time[DEACT]
            + state_time[RETURN]
            + state_time[FALLBACK],
            "clearing_duration_s": state_time[CLEAR],
            "warning_duration_s": state_time[PRE] + state_time[DEACT],
            "activation_cancelled": sum(
                a in (PRE, CLEAR) and b == "NORMAL" for a, b in transitions
            ),
            "fallback_count": sum(b == FALLBACK for _, b in transitions),
            "gate_reasons": dict(gate_results),
            "lane_vehicle_seconds": sum(len(row["actual"]["occupants"]) for row in states),
            "actual_incompatible_s": sum(bool(row["actual"]["incompatible"]) for row in states),
            "max_queue_halted_veh": {
                e: max(x["queue"][e] for x in samples.values())
                for e in next(iter(samples.values()))["queue"]
            }
            if samples
            else {},
            "spillback_proxy_seconds": {
                e: sum(x["occupancy_percent"][e] >= 70 for x in samples.values())
                for e in next(iter(samples.values()))["occupancy_percent"]
            }
            if samples
            else {},
            "starvation_wait_proxy_events": sum(
                x.get("starvation_wait_proxy_events", 0) for x in result["controller"].values()
            ),
            "signal_safety_violations": sum(
                x.get("safety_violations", 0) for x in result["controller"].values()
            ),
            "step_latency_p95_ms": quantile(result["step_latency_ms"], 0.95),
            "scope": plan["scope"],
        }
    )
    return metric


def encode_delays(rows, costs):
    return {key: asdict(value) | {"cost_s": costs[key]} for key, value in rows.items()}


def compare(baseline, arm):
    if baseline["status"] != "COMPLETED" or arm["status"] != "COMPLETED":
        return [{"group": "all", "status": "BLOCKED_RUN_FAILED"}]
    if (
        baseline["original_demand_sha256"],
        baseline["network_sha256"],
        baseline["seed"],
        baseline["cutoff_s"],
    ) != (arm["original_demand_sha256"], arm["network_sha256"], arm["seed"], arm["cutoff_s"]):
        raise ValueError("pair_provenance_mismatch")
    datasets = (baseline, arm)
    groups_all = baseline["groups"]
    if groups_all != arm["groups"]:
        raise ValueError("pair_group_mismatch")
    result = []
    for name, ids in sorted(groups_all.items()):
        parsed = [decode(p["scientific_delays"], ids) for p in datasets]
        before, after = parsed
        delta = paired_outcomes(before[0], after[0], before[1], after[1])
        metrics = [summarize(list(info[0].values())) for info in parsed]
        delta.update(
            {
                "group": name,
                "status": "DESCRIPTIVE_ONLY",
                "before_completion_rate": metrics[0]["completion_rate"],
                "after_completion_rate": metrics[1]["completion_rate"],
                "delta_person_delay_lower_bound_person_s": (
                    metrics[1]["person_delay_all_lower_bound_person_s"]
                    - metrics[0]["person_delay_all_lower_bound_person_s"]
                ),
                "before_p95_delay_s": metrics[0]["p95_delay_completed_s"],
                "after_p95_delay_s": metrics[1]["p95_delay_completed_s"],
                "before_mean_delay_completed_s": metrics[0]["mean_delay_completed_s"],
                "after_mean_delay_completed_s": metrics[1]["mean_delay_completed_s"],
            }
        )
        result.append(delta)
    return result


def decode(source, ids):
    delays, costs = {}, {}
    for key in ids:
        d = source[key].copy()
        costs[key] = d.pop("cost_s")
        delays[key] = Delay(**d)
    return delays, costs
