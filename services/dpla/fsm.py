"""Lane FSM and independent gate. State changes are proposed before readback and commit."""

from dataclasses import dataclass

from services.dpla.policy import Observation, Policy, physical, trigger, valid_nonnegative

NORMAL = "NORMAL"
PRE = "PRE_ACTIVATION_WARNING"
CLEAR = "CLEARING"
ACTIVE = "PRIORITY_ACTIVE"
DEACT = "DEACTIVATION_WARNING"
RETURN = "RETURN_TO_NORMAL"
FALLBACK = "FALLBACK"
ABORT = "ABORTED"
ALLOWED = {
    NORMAL: (PRE, ABORT),
    PRE: (NORMAL, CLEAR, ABORT),
    CLEAR: (NORMAL, ACTIVE, ABORT),
    ACTIVE: (DEACT, FALLBACK, ABORT),
    DEACT: (RETURN, FALLBACK, ABORT),
    RETURN: (NORMAL, FALLBACK, ABORT),
    FALLBACK: (DEACT, ABORT),
    ABORT: (),
}


@dataclass(frozen=True)
class Transition:
    next_state: str
    reason: str
    write_permissions: bool = False


@dataclass(frozen=True)
class GateVerdict:
    accepted: bool
    reason: str
    expected_permissions: tuple[str, ...] | None = None


class LaneSafetyGate:
    def __init__(self, baseline, policy):
        self.baseline = tuple(sorted(baseline))
        self.restricted = tuple(sorted(policy.settings["priority_vclasses"]))
        self.policy = policy

    def approve(self, stage, proposal, snapshot, warning_started, known_permissions):
        if proposal.next_state not in ALLOWED[stage]:
            return GateVerdict(False, "FORBIDDEN_TRANSITION")
        expected = {(CLEAR, ACTIVE): self.restricted, (RETURN, NORMAL): self.baseline}
        pair = (stage, proposal.next_state)
        if proposal.write_permissions != (pair in expected):
            return GateVerdict(False, "WRITE_AUTHORITY_MISMATCH")
        if not proposal.write_permissions:
            return GateVerdict(True, "NO_PERMISSION_WRITE")
        if warning_started is None or (
            snapshot.second - warning_started < self.policy.settings["warning_s"]
        ):
            return GateVerdict(False, "WARNING_INCOMPLETE")
        if reason := physical(snapshot, self.policy):
            return GateVerdict(False, reason)
        if snapshot.permissions != known_permissions:
            return GateVerdict(False, "ACTUAL_PERMISSIONS_MISMATCH")
        if snapshot.occupants or snapshot.connector_occupants:
            return GateVerdict(False, "LANE_OR_CONNECTOR_OCCUPIED")
        if not snapshot.entry_red:
            return GateVerdict(False, "ENTRY_MOVEMENT_NOT_RED")
        if snapshot.incompatible:
            return GateVerdict(False, "INCOMPATIBLE_VEHICLE")
        return GateVerdict(True, "EMPTY_RED_READBACK_REQUIRED", expected[pair])


class LaneMachine:
    def __init__(self, gate: LaneSafetyGate, policy: Policy, enabled=True):
        self.gate = gate
        self.policy = policy
        self.enabled = enabled
        self.state = NORMAL
        self.entered = 0
        self.warning_started = None
        self.normal_after = 0
        self.fallback_since = None
        self.low_since = None
        self.last_second = 0
        self.permissions = gate.baseline

    def _off(self, o):
        s = self.policy.settings
        vc = o.flows.current_vc
        ratio = o.flows.priority_ratio
        low_vc = valid_nonnegative(vc) and vc < s["off_vc_lt"]
        low_ratio = valid_nonnegative(ratio) and ratio < s["off_person_ratio_lt"]
        ratio_only = self.policy.off_mode == "RATIO_HELD"
        if ratio_only and low_vc:
            return True
        low = low_ratio or (not ratio_only and low_vc)
        if not low:
            self.low_since = None
            return False
        if self.low_since is None:
            self.low_since = o.second
        return o.second - self.low_since >= s["off_hold_s"]

    def propose(self, o: Observation, trigger_met):
        if o.second <= self.last_second:
            raise ValueError("nonmonotonic_simulation_clock")
        self.last_second = o.second
        s = self.policy.settings
        if o.permissions != self.permissions:
            return Transition(ABORT, "ACTUAL_PERMISSIONS_MISMATCH")
        if o.incompatible and self.permissions == self.gate.restricted:
            return Transition(ABORT, "INCOMPATIBLE_VEHICLE")
        if not self.enabled or self.state == ABORT:
            return None
        hazard = physical(o, self.policy)
        remaining = o.second - self.entered
        recovering = self.state in (FALLBACK, DEACT, RETURN) and self.fallback_since is not None
        if recovering and o.second - self.fallback_since >= s["recovery_timeout_s"]:
            return Transition(ABORT, "RECOVERY_TIMEOUT")
        if self.state == NORMAL and trigger_met and not hazard and o.second >= self.normal_after:
            if o.second % s["forecast_refresh_s"] == 0:
                return Transition(PRE, "TRIGGER_MET")
        if self.state in (PRE, CLEAR) and (hazard or not trigger_met):
            return Transition(NORMAL, hazard or "ACTIVATION_TRIGGER_LOST")
        if self.state == PRE and remaining >= s["warning_s"]:
            return Transition(CLEAR, "ACTIVATION_WARNING_ELAPSED")
        if self.state == CLEAR:
            if remaining >= s["clearing_timeout_s"]:
                return Transition(NORMAL, "CLEARING_TIMEOUT")
            return Transition(ACTIVE, "ACTIVATE", True)
        if self.state in (ACTIVE, DEACT, RETURN) and hazard:
            return Transition(FALLBACK, hazard)
        if self.state == ACTIVE and self._off(o):
            return Transition(DEACT, "DEACTIVATION_TRIGGER")
        if self.state == FALLBACK and not hazard:
            return Transition(DEACT, "RECOVERY_SAFE_REWARN")
        if self.state == DEACT and remaining >= s["warning_s"]:
            return Transition(RETURN, "RETURN_WARNING_ELAPSED")
        if self.state == RETURN:
            if remaining >= s["clearing_timeout_s"]:
                return Transition(ABORT, "RETURN_CLEARING_TIMEOUT")
            return Transition(NORMAL, "RESTORE_MIXED", True)
        return None

    def commit(self, proposal, verdict, second, observed_permissions):
        if not verdict.accepted or proposal.next_state not in ALLOWED[self.state]:
            raise ValueError("unapproved_transition")
        if proposal.write_permissions and observed_permissions != verdict.expected_permissions:
            raise ValueError("permission_confirmation_failed")
        next_state = proposal.next_state
        if next_state in (PRE, DEACT):
            self.warning_started = second
        if next_state == FALLBACK and self.fallback_since is None:
            self.fallback_since = second
        if next_state == NORMAL:
            self.fallback_since = None
            self.low_since = None
            self.normal_after = second + self.policy.settings["retry_cooldown_s"]
        if proposal.write_permissions:
            self.permissions = observed_permissions
        self.state, self.entered = next_state, second

    def countdown(self, second):
        if self.state in (PRE, DEACT):
            return max(0, self.policy.settings["warning_s"] - second + self.entered)
        return None

    def inspect(self, observation):
        met, predicted_vc, reason = trigger(observation, self.policy)
        change = self.propose(observation, met)
        decision = (
            self.gate.approve(
                self.state, change, observation, self.warning_started, self.permissions
            )
            if change
            else None
        )
        return met, predicted_vc, reason, change, decision
