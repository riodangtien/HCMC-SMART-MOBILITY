"""Aggregate and simulated-only read models for UI and replay consumers."""

from services.dpla.fsm import ACTIVE, CLEAR, DEACT, FALLBACK, NORMAL, PRE, RETURN
from services.dpla.policy import Flows

TOKENS = {
    NORMAL: "mixed-neutral",
    PRE: "warning-amber",
    CLEAR: "warning-amber",
    ACTIVE: "priority-violet",
    DEACT: "warning-amber",
    RETURN: "warning-amber",
    FALLBACK: "fallback-red",
    "ABORTED": "unavailable",
}


def flow(trace):
    return Flows(*trace["evaluation"]["flows"])


def egress(trace, geometry, events, comparisons):
    if (
        trace["network_version"] != "dpla-lab-v1"
        or trace["data_class"] != "SIMULATED"
        or trace["network_sha256"] != geometry["network_hash"]
    ):
        raise ValueError("untrusted_simulated_lane_source")
    measured = flow(trace)
    base = {
        "schema_version": 1,
        "purpose": "SYNTHETIC_RESEARCH_SIMULATION",
        "network_version": "dpla-lab-v1",
        "run_id": trace["run_id"],
        "time_s": trace["time_s"],
        "network_sha256": geometry["network_hash"],
        "lane_id": trace["lane_id"],
        "policy_version": trace["policy_version"],
        "data_class": "SIMULATED",
        "lane_status": trace["actual_state"],
        "direction": geometry["direction"],
        "permission_status": (
            "UNVERIFIED"
            if trace["actual_permissions_after"] is None
            else "PRIORITY"
            if tuple(trace["actual_permissions_after"]) != tuple(geometry["baseline_permissions"])
            else "MIXED"
        ),
        "warning_remaining_s": trace["warning_remaining_s"],
        "color_token": TOKENS[trace["actual_state"]],
        "reason_vi": trace["reason_vi"],
        "incident": trace["evaluation"]["hazard"],
        "status_source": "SUMO_RECORDED",
        "data_quality": (
            "INSUFFICIENT_INFORMATION"
            if trace["predicted_v_c"] is None or measured.priority_ratio is None
            else "SIMULATED_SYNTHETIC"
        ),
    }
    public_events = [
        {key: event[key] for key in ("time_s", "previous_state", "actual_state", "reason_vi")}
        for event in events
    ]
    dashboard = base | {
        "audience": "dashboard",
        "corridor_id": "dpla-lab-east",
        "lane_geometry_xy_m": geometry["shape_xy"],
        "current_v_c": measured.current_vc,
        "predicted_v_c": trace["predicted_v_c"],
        "priority_person_ratio": measured.priority_ratio,
        "activation_condition_met": trace["trigger_met"],
        "safety_gate": trace["safety_gate"],
        "event_history": public_events,
        "kpi_comparison": comparisons,
    }
    citizen = base | {
        "audience": "citizen",
        "interaction_mode": "PASSIVE_DEMO",
        "normal_planning_available": True,
    }
    return dashboard, citizen
