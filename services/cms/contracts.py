"""Strict egress views. A score is scoped to the current active synthetic trip."""

from services.cms.policy import PRIORITIES

CITIZEN_FIELDS = (
    "trip_scope",
    "status",
    "policy_version",
    "policy_status",
    "components",
    "raw_score",
    "display_score",
    "score_interval",
    "reference_threshold",
    "context_level",
    "missing_components",
    "explanation_codes",
    "explanations_vi",
    "normal_travel_available",
    "consent_state",
    "expires_s",
    "review_required",
)


def citizen_contract(decision=None):
    current = None
    if decision and "trip_scope" in decision and decision["consent_state"] == "OPTED_IN":
        if (
            decision["status"] not in ("REVOKED", "EXPIRED")
            and "TRIP_INACTIVE" not in (decision["explanation_codes"])
        ):
            current = {key: decision[key] for key in CITIZEN_FIELDS}
    return {
        "schema_version": 1,
        "purpose": "RESEARCH_SIMULATION",
        "data_class": "SYNTHETIC",
        "audience": "citizen",
        "current_trip": current,
        "basic_planning_available": True,
        "mock_appeal_available": current is not None,
        "withdraw_current_trip_available": current is not None,
        "persistence": "NO_STORE",
    }


def dashboard_contract(scenario_id, policy, decisions, metrics, groups=()):
    scenario_rows = [d for d in decisions if d["scenario_id"] == scenario_id]
    if any(d["policy_version"] != policy for d in scenario_rows):
        raise ValueError("dashboard_policy_mismatch")
    n = len(scenario_rows)
    counts = {
        key: sum(d["reference_threshold"] == key for d in scenario_rows) for key in PRIORITIES[1:]
    }
    counts["P0"] = sum(d["emergency_reference"] for d in scenario_rows)
    conflicts = sum(
        bool(d["conflicts"])
        or "THRESHOLD_CONTEXT_DIFFER" in d["explanation_codes"]
        or "CONTEXT_UNRESOLVED" in d["explanation_codes"]
        for d in scenario_rows
    )
    visible_metrics = {
        key: metrics[key]
        for key in (
            "vehicle_delay_all_lower_bound_s",
            "person_delay_all_lower_bound_person_s",
            "observed_complete_person_count",
            "scheduled",
            "completed",
            "completion_rate",
            "p95_delay_completed_s",
        )
    }
    return {
        "schema_version": 1,
        "purpose": "RESEARCH_SIMULATION",
        "data_class": "SIMULATED",
        "audience": "dashboard",
        "scenario_id": scenario_id,
        "policy_version": policy,
        "threshold_counts_p1_p4": {k: counts[k] for k in PRIORITIES[1:]},
        "independent_p0_count": counts["P0"],
        "scored": sum(counts[k] for k in PRIORITIES[1:]),
        "scenario_trip_count": n,
        "missing_component_rows": sum(bool(d["missing_components"]) for d in scenario_rows),
        "conflict_rate": conflicts / n if n else None,
        "coverage": sum(counts[k] for k in PRIORITIES[1:]) / n if n else None,
        "occupancy_basis": "SYNTHETIC_ASSUMPTION",
        "historical_scope": "Separate cohort for historical delay and synthetic scores",
        "historical_baseline": {
            key: metrics.get(key) for key in ("network", "seed", "setting", "occupancy_assumption")
        },
        "fairness_indicators": [
            {
                key: group[key]
                for key in (
                    "group",
                    "n",
                    "score_abstention_rate",
                    "p0_false_eligible",
                    "p0_missed_or_abstained",
                )
            }
            for group in groups
        ],
        "fairness_status": "DESCRIPTIVE_ONLY",
        "person_delay_metrics": visible_metrics,
    }
