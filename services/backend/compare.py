"""Comparable KPI rows for /v1/twin/what-if.

Scenario families write different KPI files (kpi.json, routing-kpi.json, the
fixture kpi), so the same quantity can sit under different keys. Each metric
lists its known keys in priority order. A row whose two sides come from
different keys is marked DEFINITION_CHECK_REQUIRED: the numbers are shown, but
nobody should read the difference as an effect before checking the definitions.
"""

METRICS = (
    (
        "mean_travel_time_s",
        "lower",
        ("mean_completed_travel_s", "duration_mean_s", "mean_actual_travel_s", "mean_completed_s"),
    ),
    (
        "person_delay_person_s",
        "lower",
        ("person_delay_all_lower_bound_person_s", "person_delay_lower_bound_s", "person_delay_s"),
    ),
    (
        "vehicle_delay_s",
        "lower",
        ("vehicle_delay_all_lower_bound_s", "vehicle_delay_s", "total_time_loss_s"),
    ),
    ("network_speed_mps", "higher", ("network_speed_proxy_mps", "network_speed_mps")),
    ("completion_rate", "higher", ("completion_rate",)),
    ("teleports", "lower", ("teleport_starts", "teleports")),
)


def flat(kpi):
    """Top-level numbers, plus those of a nested "kpi" object (fixture family)."""
    out = {}
    if not isinstance(kpi, dict):
        return out
    nested = kpi.get("kpi")
    for source in (nested if isinstance(nested, dict) else {}, kpi):
        for key, value in source.items():
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                out[key] = value
    return out


def pick(values, keys):
    for key in keys:
        if key in values:
            return key, values[key]
    return None, None


def comparable(base_kpi, variant_kpi):
    a, b = flat(base_kpi), flat(variant_kpi)
    rows = []
    for metric, direction, keys in METRICS:
        ka, va = pick(a, keys)
        kb, vb = pick(b, keys)
        if ka is None and kb is None:
            continue
        status = "UNAVAILABLE" if ka is None or kb is None else "COMPARABLE"
        if status == "COMPARABLE" and ka != kb:
            status = "DEFINITION_CHECK_REQUIRED"
        change = None
        if status != "UNAVAILABLE" and va:
            change = (vb - va) / abs(va) * 100
        rows.append(
            {
                "metric": metric,
                "direction": direction,
                "base": va,
                "variant": vb,
                "base_key": ka,
                "variant_key": kb,
                "change_pct": change,
                "status": status,
            }
        )
    return rows
