"""Product ETA containment. Historical routing decisions stay unchanged."""

import math

# SUMO's halting convention is speed < 0.1 m/s.
HALTING_SPEED_MPS = 0.1


def quality_eta(route, graph, *, departure_s, cutoff_s):
    eta = route.get("eta_s")
    if not isinstance(eta, (int, float)) or not math.isfinite(eta) or eta < 0:
        return None, "ETA_NONFINITE"
    items = route.get("edge_costs", [])
    if not items:
        return None, "ETA_EDGE_EVIDENCE_MISSING"
    seconds = []
    for item in items:
        length = graph.length.get(item["edge_id"])
        value = item.get("seconds")
        if (
            length is None
            or not isinstance(value, (float, int))
            or not math.isfinite(value)
            or value < 0
        ):
            return None, "ETA_EDGE_EVIDENCE_INVALID"
        if item["source"] == "observed_stopped_proxy":
            return None, "ETA_EDGE_STOPPED"
        if item["source"] in ("observed", "histgb") and value * HALTING_SPEED_MPS > length:
            return None, "ETA_EDGE_HALTING_CENSORED"
        seconds.append(value)
    if not math.isclose(eta, math.fsum(seconds), rel_tol=1e-8, abs_tol=1e-6):
        return None, "ETA_COST_RECONCILIATION"
    if departure_s + eta > cutoff_s:
        return None, "ETA_BEYOND_REGISTERED_WINDOW"
    return eta, None
