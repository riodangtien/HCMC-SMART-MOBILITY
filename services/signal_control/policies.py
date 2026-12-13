"""Bounded actuated and pressure policies that only propose green duration changes."""

from services.signal_control.network import active
from services.signal_control.safety import Proposal

POLICIES = ("fixed", "actuated", "pressure", "forecast-off", "forecast-on")


def bounded(value, settings):
    return round(min(settings["green_max_s"], max(settings["green_min_s"], value)))


def current_movements(site, phase):
    return [row for idx in active(site["phases"][phase]["state"]) for row in site["links"][idx]]


def pressure(site, phase, lanes, forecasts, weight):
    """Equal turn proportions per incoming lane, unit discharge, downstream lane proxy."""
    movements = current_movements(site, phase)
    turns = {}
    for row in movements:
        turns[row["from_lane"]] = turns.get(row["from_lane"], 0) + 1
    score = 0.0
    for row in movements:
        incoming, outgoing = lanes[row["from_lane"]], lanes[row["to_lane"]]
        age_bonus = min(incoming.waiting_s / max(incoming.count, 1), 60) / 60
        item = forecasts.get(row["to_edge"], {})
        penalty = weight * item.get("slowdown_index", 0) if item.get("used") else 0.0
        score += (incoming.halting + age_bonus - outgoing.halting - penalty) / turns[
            row["from_lane"]
        ]
    return score


def actuated_score(site, phase, lanes):
    """Use detected jam/presence, elapsed waiting and downstream availability."""
    movements = current_movements(site, phase)
    approaching = {r["from_lane"] for r in movements}
    departing = {r["to_lane"] for r in movements}
    demand = sum(
        max(lanes[lane].halting, lanes[lane].e2_jam or 0)
        + 0.20 * min(lanes[lane].count, 6)
        + 0.01 * min(lanes[lane].waiting_s, 120)
        for lane in approaching
    )
    supply = sum(lanes[lane].occupancy_pct / 100 for lane in departing) / len(departing)
    return demand * (1 - supply)


def propose(policy, state, gate):
    if policy not in POLICIES:
        raise ValueError("Unknown policy.")
    if policy == "fixed":
        return Proposal(None, "native_fixed_time")
    if not active(state.lamps):
        return Proposal(None, "native_clearance")
    turn = gate.next_green(state.phase)
    if policy == "actuated":
        base = actuated_score(gate.site, state.phase, state.lanes)
        other = actuated_score(gate.site, turn, state.lanes)
        reason = "detector_queue_and_wait"
    else:
        forecasts = state.forecast if policy == "forecast-on" else {}
        weight = gate.settings["forecast_weight"]
        base = pressure(gate.site, state.phase, state.lanes, forecasts, weight)
        other = pressure(gate.site, turn, state.lanes, forecasts, weight)
        reason = (
            "pressure_with_h5"
            if any(row.get("used") for row in forecasts.values())
            else ("pressure_feedback")
        )
    native = gate.phases[state.phase]["duration_s"]
    return Proposal(bounded(native + 3 * (base - other), gate.settings), reason)
