"""Reproducible synthetic cases. No surveyed profiles or between-trip identity."""

from dataclasses import replace
from random import Random

from services.cms.domain import Claim, Trip
from services.cms.policy import REFERENCE


def make_case(index, config, capacity, rng, policy=REFERENCE):
    modes = list(capacity) + ["unknown"]
    mode = modes[index % len(modes)]
    contexts = ("normal", "peak", "incident", "rain_flood")
    clock = config["clock_s"]
    expiry = config["expires_s"]
    occupancy = rng.choice([1, 2, 3, 4, 12, 24]) if mode != "unknown" else None
    if occupancy is not None:
        occupancy = min(occupancy, capacity[mode])
    response = ("accepted", "declined", "no_offer", "fixed_schedule")[rng.randrange(4)]
    consent = "DECLINED" if (index // len(modes)) % 11 == 0 else "OPTED_IN"
    profile = (
        "complete",
        "complete",
        "complete",
        "missing",
        "expired",
        "unverified",
        "revoked",
        "conflicting",
    )[index % 8]
    urgency = rng.choice(("routine", "scheduled_care", "emergency_transport"))
    duty = mode in ("ambulance", "fire_truck") and index % 3 != 0
    context = contexts[(index // len(modes)) % 4] if index % 31 else "unknown"
    case = Trip(
        trip_id=f"syn-trip-{index:04}",
        scenario_id="syn-scenario-cms-fixture",
        vehicle_class=mode,
        travel_mode=mode,
        occupancy=occupancy,
        original_departure_s=clock + 30,
        planned_route=("syn-edge-a", "syn-edge-b"),
        context=context,
        consent=consent,
        response=response,
        created_s=clock - 200,
        expires_s=expiry,
        policy_version=policy,
        flood_detour=(None, False, True)[index % 3],
        clock_hour=(7, 8, 9, 16)[index % 4],
    )
    values = {
        "urgency": urgency,
        "occupancy": occupancy,
        "mode": mode if mode != "unknown" else None,
        "accessibility": rng.randrange(4) == 0,
        "response": response,
        "emergency_duty": duty,
    }
    claims = [
        make_claim(case, kind, value, clock) for kind, value in values.items() if value is not None
    ]
    target = ("urgency", "occupancy", "mode", "accessibility", "response", "emergency_duty")[
        (index // 8) % 6
    ]
    claims = alter(claims, target, profile, clock)
    return case, claims, profile, duty


def make_claim(trip, kind, value, clock, *, issuer=None, suffix="a"):
    if issuer is None:
        issuer = "mock-operator" if kind in ("mode", "emergency_duty") else "mock-scenario"
    return Claim(
        f"syn-claim-{trip.trip_id.removeprefix('syn-trip-')}-{kind.replace('_', '-')}-{suffix}",
        trip.trip_id,
        kind,
        value,
        clock - 20,
        min(clock + 300, trip.expires_s),
        issuer=issuer,
    )


def alter(claims, kind, state, clock):
    matched = [claim for claim in claims if claim.kind == kind]
    if not matched or state == "complete":
        return claims
    original = matched[0]
    others = [claim for claim in claims if claim.kind != kind]
    if state == "missing":
        return others
    if state == "expired":
        return [*others, replace(original, expires_s=clock)]
    if state == "unverified":
        return [*others, replace(original, verification="UNVERIFIED")]
    if state == "revoked":
        return [*others, replace(original, revoked=True)]
    alternative = {
        "urgency": "scheduled_care" if original.value == "routine" else "routine",
        "occupancy": 0 if original.value else 1,
        "mode": "bus" if original.value == "car" else "car",
        "accessibility": not original.value,
        "response": "declined" if original.value == "accepted" else "accepted",
        "emergency_duty": not original.value,
    }
    return [
        *others,
        original,
        replace(
            original,
            claim_id=original.claim_id[:-1] + "b",
            value=alternative[kind],
        ),
    ]


def cases(plan, capacity):
    config = plan["fixture"]
    rng = Random(config["seed"])
    return [make_case(index, config, capacity, rng) for index in range(config["count"])]
