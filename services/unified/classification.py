"""Three simulated speed-ratio labels, separate from the capacity-based visual bands."""

from dataclasses import dataclass
from math import isfinite

LABELS = ("CLEAR", "SLOW", "CONGESTED")
OUTPUT_LABELS = (*LABELS, "UNKNOWN")


def finite(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and isfinite(value)


def speed_label(speed_mps, speed_limit_mps, config):
    if (
        not finite(speed_mps)
        or not finite(speed_limit_mps)
        or speed_mps < 0
        or speed_limit_mps <= 0
    ):
        return "UNKNOWN"
    ratio = speed_mps / speed_limit_mps
    if ratio < config["congested_below"]:
        return "CONGESTED"
    if ratio < config["slow_below"]:
        return "SLOW"
    return "CLEAR"


def visual_token(vc, source=None):
    if source not in ("VALIDATED_CAPACITY", "DECLARED_SYNTHETIC_CAPACITY"):
        return "UNKNOWN"
    if not finite(vc) or vc < 0:
        return "UNKNOWN"
    return (
        "VC_FREE"
        if vc < 0.70
        else "VC_SLOW"
        if vc < 0.95
        else "VC_CONGESTED"
        if vc < 1.20
        else "VC_STOP"
    )


@dataclass(frozen=True)
class StateClassification:
    traffic_state_label: str
    visual_severity_token: str
    data_quality_status: str
    task_type: str


def current_state(speed, speed_limit, config, vc=None, capacity_source=None):
    label = speed_label(speed, speed_limit, config)
    return StateClassification(
        label,
        visual_token(vc, capacity_source),
        "RULE_DERIVED_SIMULATION" if label != "UNKNOWN" else "UNKNOWN",
        "CURRENT_RULE_STATE",
    )
