"""Safety bounds and monitoring independent of the policy and predictor."""

from dataclasses import dataclass
from math import isfinite

from services.signal_control.network import active


class SafetyViolation(RuntimeError):
    """Stop a simulation with an unexpected live signal state."""


@dataclass(frozen=True)
class Queue:
    count: int | None
    halting: int | None
    e2_jam: int | None
    occupancy_pct: float | None
    waiting_s: float | None
    speed_mps: float | None
    density_veh_km: float | None
    detectors_present: bool
    arrived_observed_count: int | None = None
    left_observed_count: int | None = None


@dataclass(frozen=True)
class State:
    time_s: int
    sample_s: int
    graph_sha256: str
    phase: int
    spent_s: float
    remaining_s: float
    lamps: str
    lanes: dict[str, Queue]
    forecast: dict
    program_id: str


@dataclass(frozen=True)
class Proposal:
    target_green_s: float | None
    reason: str


@dataclass(frozen=True)
class Approval:
    remaining_s: float | None
    reason: str
    accepted: bool
    fallback: bool = False


class PhaseTransitionManager:
    """Validate the actual one-second SUMO timeline, including native clearances."""

    def __init__(self, site, settings):
        self.site = site
        self.settings = settings
        self.previous = None
        self.start_s = None
        self.transitions = 0
        self.last_service = {idx: 0 for idx in site["links"]}
        self.max_service_gap_s = 0

    def verify(self, state):
        phases = self.site["phases"]
        if (
            state.program_id != self.site["program_id"]
            or not 0 <= state.phase < len(phases)
            or phases[state.phase]["state"] != state.lamps
        ):
            raise SafetyViolation("unexpected_native_program_or_lamps")
        green = active(state.lamps)
        if any(a in green and b in green for a, b in self.site["foes"]):
            raise SafetyViolation("conflicting_actual_green")
        if self.previous is None:
            self.start_s = state.time_s
        elif state.time_s != self.previous.time_s + 1:
            raise SafetyViolation("actual_timeline_gap")
        elif state.phase != self.previous.phase:
            prior = phases[self.previous.phase]
            duration = state.time_s - self.start_s
            if state.phase != prior["next"]:
                raise SafetyViolation("native_phase_skipped")
            if active(prior["state"]):
                if not self.settings["green_min_s"] <= duration <= self.settings["green_max_s"]:
                    raise SafetyViolation(f"green_duration_out_of_bounds:{duration}")
            elif duration != prior["duration_s"]:
                raise SafetyViolation(f"native_clearance_changed:{duration}")
            self.start_s = state.time_s
            self.transitions += 1
        elapsed = state.time_s - self.start_s
        limit = self.settings["green_max_s"] if green else phases[state.phase]["duration_s"]
        if elapsed >= limit:
            raise SafetyViolation("actual_phase_overrun")
        for movement, last in self.last_service.items():
            red = state.time_s - last - 1
            self.max_service_gap_s = max(self.max_service_gap_s, red)
            if red > self.settings["waiting_limit_s"]:
                raise SafetyViolation(f"bounded_red_service_exceeded:{movement}:{red}")
            if movement in green:
                self.last_service[movement] = state.time_s
        self.previous = state


class SafetyGate:
    def __init__(self, site, settings, graph_sha256):
        self.site, self.settings, self.graph_sha256 = site, settings, graph_sha256
        self.phases = site["phases"]
        self.movements = site["links"]
        self.incoming = {row["from_lane"] for links in self.movements.values() for row in links}
        self.outgoing = {row["to_lane"] for links in self.movements.values() for row in links}
        green = [p for p in self.phases if active(p["state"])]
        yellow = [p["duration_s"] for p in self.phases if "y" in p["state"]]
        all_red = [p["duration_s"] for p in self.phases if set(p["state"]) == {"r"}]
        if (
            len(green) != 2
            or not 1 <= settings["green_min_s"] <= settings["green_max_s"]
            or not all(
                settings["green_min_s"] <= p["duration_s"] <= settings["green_max_s"] for p in green
            )
            or not yellow
            or set(yellow) != {settings["yellow_s"]}
            or (set(all_red) if all_red else {None}) != {settings["all_red_s"]}
            or settings["green_max_s"] + sum(yellow + all_red) > settings["waiting_limit_s"]
            or not 0 < settings["spillback_occupancy_pct"] <= 100
        ):
            raise ValueError("Timing constraints do not match the audited native program.")

    def blocked(self, phase_index, state):
        return any(
            state.lanes[m["to_lane"]].occupancy_pct >= self.settings["spillback_occupancy_pct"]
            or state.lanes[m["to_lane"]].count >= m["downstream_storage_veh_proxy"]
            for idx in active(self.phases[phase_index]["state"])
            for m in self.movements[idx]
        )

    def next_green(self, phase_index):
        cursor = self.phases[phase_index]["next"]
        while not active(self.phases[cursor]["state"]):
            cursor = self.phases[cursor]["next"]
        return cursor

    def data_problem(self, state):
        if state.graph_sha256 != self.graph_sha256:
            return "graph_version_mismatch"
        if state.time_s != state.sample_s:
            return "stale_state"
        for lane in self.incoming | self.outgoing:
            row = state.lanes.get(lane)
            if (
                row is None
                or row.count is None
                or row.halting is None
                or row.waiting_s is None
                or row.occupancy_pct is None
                or (lane in self.incoming and not row.detectors_present)
            ):
                return "missing_or_invalid_detector_state"
        return None

    def _native_fallback(self, state, reason):
        target = self.phases[state.phase]["duration_s"]
        remaining = max(1, target - state.spent_s)
        if not active(state.lamps) or abs(remaining - state.remaining_s) < 0.5:
            remaining = None
        return Approval(remaining, reason, False, True)

    def validate(self, state, proposal, failure=None):
        if failure:
            return self._native_fallback(state, failure)
        if proposal.target_green_s is None:
            return Approval(None, proposal.reason, True)
        if not active(state.lamps):
            return Approval(None, "native_clearance_locked", False)
        if self.data_problem(state):
            return self._native_fallback(state, self.data_problem(state))
        target = proposal.target_green_s
        if (
            type(target) not in (int, float)
            or not isfinite(target)
            or target != round(target)
            or not self.settings["green_min_s"] <= target <= self.settings["green_max_s"]
        ):
            return self._native_fallback(state, "invalid_green_target")
        remaining = max(1, target - state.spent_s)
        if abs(remaining - state.remaining_s) < 0.5:
            return Approval(None, "already_scheduled", True)
        if remaining > state.remaining_s and self.blocked(state.phase, state):
            return Approval(None, "extension_blocked_downstream", False)
        if (
            remaining < state.remaining_s
            and self.blocked(self.next_green(state.phase), state)
            and not self.blocked(state.phase, state)
        ):
            return Approval(None, "early_switch_blocked_downstream", False)
        if (
            remaining > state.remaining_s
            and state.spent_s + remaining > self.settings["green_max_s"]
        ):
            return Approval(None, "extension_exceeds_maximum_green", False)
        return Approval(remaining, proposal.reason, True)
