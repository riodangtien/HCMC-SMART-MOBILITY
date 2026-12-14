"""Immutable synthetic inputs with strict scope and no free-text personal fields."""

import re
from dataclasses import dataclass

CAPACITY_MODES = tuple(
    "motorcycle car bus brt school_bus metro bicycle ambulance fire_truck delivery".split()
)
CONTEXTS = ("normal", "peak", "incident", "rain_flood")
RESPONSES = ("accepted", "declined", "no_offer", "fixed_schedule")
CLAIM_KINDS = ("urgency", "occupancy", "mode", "accessibility", "response", "emergency_duty")
VERIFY = ("VERIFIED_SYNTHETIC", "UNVERIFIED", "MISSING", "EXPIRED", "REVOKED", "CONFLICTING")


def token(value, prefix):
    return isinstance(value, str) and re.fullmatch(prefix + r"[a-z0-9][a-z0-9-]{0,39}", value)


def seconds(value):
    if type(value) is not int or value < 0:
        raise ValueError("invalid_simulation_clock")
    return value


def occupancy_valid(value, capacity):
    return type(value) is int and capacity is not None and 0 <= value <= capacity


@dataclass(frozen=True, slots=True)
class Trip:
    trip_id: str
    scenario_id: str
    vehicle_class: str
    travel_mode: str
    occupancy: int | None
    original_departure_s: int
    planned_route: tuple[str, ...]
    context: str
    consent: str
    response: str
    created_s: int
    expires_s: int
    policy_version: str
    flood_detour: bool | None = None
    clock_hour: int | None = None
    status: str = "ACTIVE"
    schema_version: int = 1
    data_class: str = "SYNTHETIC"
    provenance: str = "phase03f1-seeded-fixture"

    def __post_init__(self):
        if (
            not token(self.trip_id, "syn-trip-")
            or not token(self.scenario_id, "syn-scenario-")
            or type(self.planned_route) is not tuple
            or not self.planned_route
            or any(not token(edge, "syn-edge-") for edge in self.planned_route)
            or self.data_class != "SYNTHETIC"
            or self.provenance != "phase03f1-seeded-fixture"
            or type(self.schema_version) is not int
            or self.schema_version != 1
        ):
            raise ValueError("invalid_synthetic_scope")
        if (
            self.vehicle_class not in (*CAPACITY_MODES, "unknown")
            or self.travel_mode not in (*CAPACITY_MODES, "unknown")
            or self.context not in (*CONTEXTS, "unknown")
            or self.response not in RESPONSES
            or self.consent not in ("OPTED_IN", "DECLINED", "REVOKED")
            or self.status not in ("CREATED", "ACTIVE", "COMPLETED", "EXPIRED", "REVOKED", "PURGED")
            or not isinstance(self.policy_version, str)
            or not re.fullmatch(r"CMS_RESEARCH_[A-Z0-9_]{1,48}", self.policy_version)
            or (self.occupancy is not None and type(self.occupancy) is not int)
            or (
                self.clock_hour is not None
                and (type(self.clock_hour) is not int or not 0 <= self.clock_hour < 24)
            )
            or (self.flood_detour is not None and type(self.flood_detour) is not bool)
        ):
            raise ValueError("invalid_trip_attribute")
        if (
            not seconds(self.created_s)
            <= seconds(self.original_departure_s)
            < seconds(self.expires_s)
        ):
            raise ValueError("invalid_trip_time_window")


@dataclass(frozen=True, slots=True)
class Claim:
    claim_id: str
    trip_id: str
    kind: str
    value: str | int | bool | None
    issued_s: int
    expires_s: int
    verification: str = "VERIFIED_SYNTHETIC"
    issuer: str = "mock-scenario"
    revoked: bool = False
    data_class: str = "SYNTHETIC"
    schema_version: int = 1

    def __post_init__(self):
        if (
            not token(self.claim_id, "syn-claim-")
            or not token(self.trip_id, "syn-trip-")
            or self.kind not in CLAIM_KINDS
            or self.verification not in VERIFY
            or self.issuer not in ("mock-scenario", "mock-operator", "mock-review")
            or (self.kind == "emergency_duty" and self.issuer != "mock-operator")
            or self.data_class != "SYNTHETIC"
            or type(self.revoked) is not bool
            or type(self.schema_version) is not int
            or self.schema_version != 1
            or not seconds(self.issued_s) < seconds(self.expires_s)
        ):
            raise ValueError("invalid_synthetic_claim")
        if self.value is None:
            if self.verification == "VERIFIED_SYNTHETIC":
                raise ValueError("verified_claim_needs_value")
            return
        valid = {
            "urgency": lambda v: v in ("routine", "scheduled_care", "emergency_transport"),
            "occupancy": lambda v: type(v) is int,
            "mode": lambda v: v in CAPACITY_MODES,
            "accessibility": lambda v: type(v) is bool,
            "response": lambda v: v in RESPONSES,
            "emergency_duty": lambda v: type(v) is bool,
        }
        if not valid[self.kind](self.value) or type(self.value) not in (str, int, bool):
            raise ValueError("invalid_claim_value")


def verify_scope(trip, claims):
    if any(not isinstance(c, Claim) or c.trip_id != trip.trip_id for c in claims):
        raise ValueError("claim_scope_mismatch")
    if len({c.claim_id for c in claims}) != len(claims):
        raise ValueError("duplicate_claim_id")


def resolve(claims, kind, at_s):
    matching = [claim for claim in claims if claim.kind == kind]
    states = set()
    active = set()
    for claim in matching:
        if claim.revoked or claim.verification == "REVOKED":
            states.add("REVOKED")
        elif at_s >= claim.expires_s or claim.verification == "EXPIRED":
            states.add("EXPIRED")
        elif at_s < claim.issued_s:
            states.add("UNVERIFIED")
        elif claim.verification == "VERIFIED_SYNTHETIC":
            active.add(claim.value)
        else:
            states.add(claim.verification)
    if len(active) > 1 or "CONFLICTING" in states:
        return None, "CONFLICTING"
    if active:
        return next(iter(active)), "VERIFIED_SYNTHETIC"
    for status in ("REVOKED", "EXPIRED", "UNVERIFIED", "MISSING"):
        if status in states:
            return None, status
    return None, "MISSING"
