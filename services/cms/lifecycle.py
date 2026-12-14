"""In-memory, single-trip session with monotonic simulation time and mock corrections."""

from dataclasses import replace

from services.cms.domain import Claim, seconds, verify_scope
from services.cms.engine import evaluate


class TripSession:
    def __init__(self, trip, claims, registry):
        if trip.status != "CREATED":
            raise ValueError("session_requires_created_trip")
        claims = tuple(claims)
        verify_scope(trip, claims)
        self._trip = trip
        self._claims = claims
        self._registry = registry
        self._last_s = trip.created_s
        self._expires_s = trip.expires_s
        self.state = "CREATED"
        self.purge_cause = None

    def _advance(self, at_s):
        if seconds(at_s) < self._last_s:
            raise ValueError("clock_rollback")
        self._last_s = at_s
        if self._trip is not None and at_s >= self._expires_s:
            self._purge("EXPIRED")

    def activate(self, at_s):
        self._advance(at_s)
        if self.state != "CREATED":
            raise ValueError("inactive_trip")
        self.state = "ACTIVE"
        self._trip = replace(self._trip, status="ACTIVE")

    def read(self, at_s):
        self._advance(at_s)
        if self.state != "ACTIVE":
            return {
                "state": self.state,
                "purge_cause": self.purge_cause,
                "normal_travel_available": True,
                "current_trip": None,
            }
        return evaluate(self._trip, self._claims, self._registry, at_s)

    def _purge(self, cause):
        self.state = cause
        self._trip = None
        self._claims = ()
        self.purge_cause = cause
        self.state = "PURGED"

    def close(self, cause, at_s):
        self._advance(at_s)
        if cause not in ("COMPLETED", "REVOKED"):
            raise ValueError("invalid_closure_cause")
        if self._trip is not None:
            self._purge(cause)
        return self.read(at_s)

    def correct(self, replacement: Claim, at_s):
        before = self.read(at_s)
        if self.state != "ACTIVE" or self._trip.consent != "OPTED_IN":
            raise ValueError("appeal_requires_active_consent")
        if (
            replacement.issuer != "mock-review"
            or replacement.verification != "VERIFIED_SYNTHETIC"
            or replacement.revoked
            or not self._trip.created_s <= replacement.issued_s <= at_s < replacement.expires_s
        ):
            raise ValueError("invalid_mock_correction")
        verify_scope(self._trip, (replacement,))
        if self._trip.policy_version not in self._registry.policies:
            raise ValueError("unresolved_policy")
        if replacement.kind == "emergency_duty":
            raise ValueError("emergency_duty_requires_scenario_operator")
        if replacement.kind == "occupancy" and not (
            0 <= replacement.value <= self._registry.capacity.get(self._trip.vehicle_class, -1)
        ):
            raise ValueError("invalid_occupancy_correction")
        if replacement.kind == "mode" and replacement.value != self._trip.vehicle_class:
            raise ValueError("mode_correction_must_match_fixture")
        field = {"occupancy": "occupancy", "response": "response", "mode": "travel_mode"}.get(
            replacement.kind
        )
        updated = replace(self._trip, **{field: replacement.value}) if field else self._trip
        claims = tuple(c for c in self._claims if c.kind != replacement.kind) + (replacement,)
        verify_scope(updated, claims)
        after = evaluate(updated, claims, self._registry, at_s)
        self._trip, self._claims = updated, claims
        return {
            "status": "RECALCULATED_MOCK",
            "updated_claim_kind": replacement.kind,
            "previous_status": before["status"],
            "previous_reference_threshold": before["reference_threshold"],
            "changed_components": [
                key
                for key, value in after["components"].items()
                if value != before["components"].get(key)
            ],
            "explanation_codes": after["explanation_codes"],
            "current_trip": after,
        }
