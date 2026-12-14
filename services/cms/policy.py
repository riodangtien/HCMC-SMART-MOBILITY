"""Registered research parameters, decimal scoring and contextual reference rows."""

import json
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from types import MappingProxyType

from services.cms.domain import CONTEXTS, occupancy_valid

PLAN_PATH = Path(__file__).resolve().parents[2] / "simulation/configs/phase03f1-research-plan.json"
COMPONENTS = ("U", "O", "M", "A", "F")
REFERENCE = "CMS_RESEARCH_REFERENCE_V1"
VARIANTS = ("threshold_only", "context_only", "context_override", "conservative_unresolved")
PRIORITIES = ("P0", "P1", "P2", "P3", "P4")
TRANSIT = ("bus", "brt", "school_bus")
ZERO = Decimal(0)
ONE = Decimal(1)


@dataclass(frozen=True, slots=True)
class Policy:
    version: str
    status: str
    weights: MappingProxyType

    @classmethod
    def from_record(cls, record, tolerance):
        weights = {key: Decimal(str(value)) for key, value in record["weights"].items()}
        if (
            set(weights) != set(COMPONENTS)
            or any(not x.is_finite() or x < ZERO or x > ONE for x in weights.values())
            or abs(sum(weights.values()) - ONE) > tolerance
            or record["status"] not in ("REFERENCE", "EXPERIMENTAL", "PROPOSED")
        ):
            raise ValueError("invalid_research_policy")
        return cls(record["id"], record["status"], MappingProxyType(weights))


class Registry:
    def __init__(self, plan):
        if plan["schema_version"] != 1 or plan["purpose"] != "RESEARCH_SIMULATION":
            raise ValueError("invalid_research_registry")
        tolerance = Decimal(plan["weight_tolerance"])
        if not tolerance.is_finite() or not ZERO <= tolerance <= Decimal("0.000000001"):
            raise ValueError("invalid_weight_tolerance")
        records = [Policy.from_record(value, tolerance) for value in plan["policy_registry"]]
        self.policies = MappingProxyType({p.version: p for p in records})
        if len(records) != len(self.policies) or REFERENCE not in self.policies:
            raise ValueError("invalid_research_policy_versions")
        if plan["thresholds"] != {"P1": 70, "P2": 50, "P3": 30, "P4": 0}:
            raise ValueError("invalid_reference_thresholds")
        self.thresholds = MappingProxyType(dict(plan["thresholds"]))
        self.capacity = MappingProxyType(dict(plan["synthetic_capacities"]))
        self.table = MappingProxyType({k: tuple(v) for k, v in plan["context_table"].items()})
        if (
            plan["context_categories"] != list(CONTEXTS)
            or any(len(row) != 4 or set(row) - set(PRIORITIES) for row in self.table.values())
            or any(type(n) is not int or n <= 0 for n in self.capacity.values())
            or self.table["on_duty"] != ("P0",) * 4
            or any("P0" in row for k, row in self.table.items() if k != "on_duty")
        ):
            raise ValueError("invalid_context_registry")

    @classmethod
    def load(cls, path=PLAN_PATH):
        return cls(json.loads(path.read_text(encoding="utf-8")))


def threshold(raw, thresholds):
    value = Decimal(str(raw))
    if not value.is_finite() or not ZERO <= value <= 100:
        raise ValueError("score_out_of_range")
    return next(level for level in PRIORITIES[1:] if value >= thresholds[level])


def display(raw):
    return str(raw.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def normalized_mode(mode, occupants):
    if mode in (*TRANSIT, "metro", "bicycle"):
        return ONE, "SUSTAINABLE_MODE"
    if mode in (None, "unknown"):
        return None, "UNKNOWN_MODE"
    if occupants is not None and occupants >= 3:
        return Decimal("0.7"), "HIGH_OCCUPANCY"
    if mode == "motorcycle":
        return Decimal("0.3"), "MOTORCYCLE"
    if mode == "car" and occupants == 1:
        return ZERO, "SOLO_CAR"
    return None, "MODE_UNRESOLVED"


def check_occupancy(trip, value, capacity):
    if trip.occupancy is not None and not occupancy_valid(trip.occupancy, capacity):
        return None, "INVALID_OCCUPANCY"
    if value is not None and not occupancy_valid(value, capacity):
        return None, "INVALID_OCCUPANCY"
    if value is not None and trip.occupancy is not None and value != trip.occupancy:
        return None, "CONFLICTING"
    return value, None


def contextual(trip, registry, mode, occupants, accessible, urgency, emergency):
    if emergency:
        return "P0", {"on_duty": "P0"}, "P0_SYNTHETIC_DUTY"
    if trip.context not in CONTEXTS:
        return None, {}, "UNKNOWN_CONTEXT"
    index = CONTEXTS.index(trip.context)
    rows = {}
    if mode in TRANSIT:
        rows["bus_group"] = registry.table["bus_group"][index]
    if occupants is not None and occupants >= 3:
        rows["high_occupancy"] = registry.table["high_occupancy"][index]
    if accessible is True and urgency == "scheduled_care":
        rows["access"] = registry.table["access"][index]
    if mode == "delivery":
        rows["delivery"] = registry.table["delivery"][index]
        if trip.context == "peak" and (trip.clock_hour is None or 7 <= trip.clock_hour < 9):
            rows["delivery"] = None
    if mode == "car" and occupants == 1:
        rows["solo_car"] = registry.table["solo_car"][index]
    if mode == "motorcycle":
        rows["motorcycle"] = registry.table["motorcycle"][index]
        if trip.context == "rain_flood" and trip.flood_detour is not True:
            rows["motorcycle"] = "P4" if trip.flood_detour is False else None
    if not rows:
        return None, rows, "CONTEXT_UNMAPPED"
    if len(set(rows.values())) != 1 or None in rows.values():
        return None, rows, "CONTEXT_UNRESOLVED"
    return next(iter(rows.values())), rows, "CONTEXT_REFERENCE"


def comparison(score_level, context_level, context_code, emergency):
    if emergency:
        return dict.fromkeys(VARIANTS, "P0")
    compatible = score_level if score_level and score_level == context_level else None
    override = context_level
    if context_code == "CONTEXT_UNMAPPED":
        override = score_level
    return dict(zip(VARIANTS, (score_level, context_level, override, compatible), strict=True))
