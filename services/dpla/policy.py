"""Research-only DPLA policy registry, flow and trigger evaluation."""

import math
from collections import deque
from dataclasses import dataclass
from typing import NamedTuple

COVERED_LEVELS = frozenset(("P0", "P1", "P2", "P3", "P4"))
PRIORITY = frozenset(("P0", "P1", "P2"))


@dataclass(frozen=True)
class Policy:
    policy_id: str
    off_mode: str
    settings: dict

    def __post_init__(self):
        s = self.settings
        if (
            self.off_mode not in ("OR_HELD", "RATIO_HELD")
            or s["status"] != "REFERENCE_RESEARCH_ONLY"
            or s["lanes_each_direction_min"] < 3
            or s["warning_s"] < 180
            or s["off_hold_s"] < 600
            or s["forecast_horizon_s"] != 900
            or s["capacity_provenance"] != "DECLARED_SYNTHETIC_CAPACITY"
            or not math.isfinite(s["capacity_veh_h"])
            or s["capacity_veh_h"] <= 0
            or not 0 <= s["off_vc_lt"] < s["activation_vc_gt"]
            or not 0 <= s["off_person_ratio_lt"] < s["activation_person_ratio_gte"] <= 1
            or set(s["priority_vclasses"]) != {"bus", "emergency", "hov"}
        ):
            raise ValueError("invalid_synthetic_research_policy")

    @classmethod
    def from_plan(cls, plan, policy_id, overrides=None):
        if plan["scope"] != "SYNTHETIC_RESEARCH_SIMULATION":
            raise ValueError("unapproved_policy_scope")
        options = plan["reference_options"][policy_id]
        changes = overrides or {}
        if set(changes) - {"activation_vc_gt", "activation_person_ratio_gte"}:
            raise ValueError("unsupported_sensitivity_override")
        return cls(policy_id, options["off_mode"], plan["reference"] | changes)


class Flows(NamedTuple):
    vehicles: int
    people: int
    priority_people: int
    unresolved_people: int
    unknown_occupancy_vehicles: int
    current_vc: float | None
    priority_ratio: float | None


class PersonFlow:
    def __init__(self, window_s):
        self.window_s = window_s
        self.rows = deque()
        self.passed = set()

    def push(self, second, ids, trips, admissible_levels):
        for identifier in sorted(set(ids) - self.passed):
            self.passed.add(identifier)
            trip = trips.get(identifier)
            occupancy = trip["occupancy"] if trip else None
            level = admissible_levels.get(identifier)
            self.rows.append((second, occupancy, level))
        while self.rows and self.rows[0][0] <= second - self.window_s:
            self.rows.popleft()

    def measure(self, second, capacity):
        occupancy = [n for _, n, _ in self.rows if type(n) is int and n >= 0]
        total = sum(occupancy)
        vehicle_count = len(self.rows)
        missing = vehicle_count - len(occupancy)
        priority = sum(
            n for _, n, level in self.rows if type(n) is int and n >= 0 and level in PRIORITY
        )
        unresolved = sum(
            n
            for _, n, level in self.rows
            if type(n) is int and n >= 0 and level not in COVERED_LEVELS
        )
        duration = min(second, self.window_s)
        vc = vehicle_count * 3600 / duration / capacity if duration and capacity else None
        ratio = priority / total if total and not missing else None
        return Flows(vehicle_count, total, priority, unresolved, missing, vc, ratio)


@dataclass(frozen=True)
class Predictor:
    """Forward published synthetic scenarios without future observed SUMO state."""

    slots: tuple

    def estimate(self, observed_s, settings, available):
        if not available:
            return None, None
        refresh = settings["forecast_refresh_s"]
        as_of = observed_s // refresh * refresh
        next_s = as_of + settings["forecast_horizon_s"]
        projected = sum(as_of < slot <= next_s for slot in self.slots)
        return as_of, projected * 3600 / settings["forecast_horizon_s"]


@dataclass(frozen=True)
class Observation:
    second: int
    data_second: int
    predicted_at_s: int | None
    predicted_veh_h: float | None
    capacity_veh_h: float | None
    flows: Flows
    geometry_valid: bool
    detectors_valid: bool
    signal_valid: bool
    entry_red: bool
    hazard: str | None
    occupants: tuple[str, ...]
    connector_occupants: tuple[str, ...]
    permissions: tuple[str, ...]
    incompatible: tuple[str, ...] = ()


def valid_nonnegative(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def physical(obs, policy):
    if not obs.geometry_valid:
        return "GEOMETRY_INVALID"
    if not 0 <= obs.second - obs.data_second <= policy.settings["observer_ttl_s"]:
        return "OBSERVATION_STALE"
    if not obs.detectors_valid:
        return "DETECTOR_MISSING"
    if not obs.signal_valid:
        return "SIGNAL_MISMATCH"
    return obs.hazard


def trigger(obs, policy):
    s = policy.settings
    reason = physical(obs, policy)
    if reason:
        return False, None, reason
    capacity = obs.capacity_veh_h
    if not valid_nonnegative(capacity) or capacity == 0:
        return False, None, "CAPACITY_UNKNOWN"
    if (
        obs.predicted_at_s is None
        or not 0 <= obs.second - obs.predicted_at_s <= s["forecast_ttl_s"]
        or not valid_nonnegative(obs.predicted_veh_h)
    ):
        return False, None, "FORECAST_UNAVAILABLE"
    forecast_vc = obs.predicted_veh_h / capacity
    ratio = obs.flows.priority_ratio
    if obs.second < s["forecast_refresh_s"] or not valid_nonnegative(ratio) or ratio > 1:
        return False, forecast_vc, "PERSON_FLOW_UNAVAILABLE"
    if forecast_vc <= s["activation_vc_gt"]:
        return False, forecast_vc, "V_C_BELOW_TRIGGER"
    if ratio < s["activation_person_ratio_gte"]:
        return False, forecast_vc, "PERSON_RATIO_BELOW_TRIGGER"
    return True, forecast_vc, "TRIGGER_MET"
