"""Synthetic-only coordination over audited movements with one TraCI owner."""

from dataclasses import replace

from services.signal_control.controller import SignalController
from services.signal_control.network import active
from services.signal_control.policies import bounded, current_movements, pressure
from services.signal_control.safety import Proposal


class Persistence:
    """A closed-minute synthetic comparator. It has no learned registry weights."""

    def __init__(self, site, settings, speeds):
        self.site = site
        self.settings = settings
        self.speeds = speeds
        self.targets = set(speeds)
        self.failure = None
        self.calls = self.rows = 0

    def required_edges(self):
        return self.targets

    def assess(self, closed, second):
        self.calls += 1
        result = {}
        for edge in sorted(self.targets):
            row = closed.get(edge)
            supported = bool(
                row and row["vehicle_count_mean"] * 60 >= self.settings["minimum_vehicle_samples"]
            )
            speed = row["speed_mps"] if supported else None
            self.rows += int(supported)
            result[edge] = {
                "as_of_s": second,
                "source": self.settings["identity"],
                "horizon_min": self.settings["control_horizon_min"],
                "speed_mps": speed,
                "slowdown_index": max(0.0, min(1.0, 1 - speed / self.speeds[edge]))
                if supported
                else None,
                "status": "SUPPORTED" if supported else "UNAVAILABLE",
                "used": supported,
                "reason": None if supported else "insufficient_closed_minute_exposure",
            }
        return result


def contrast(site, phase, other, forecasts, threshold):
    """Require equal coverage of both candidate stages and a non-common phase effect."""
    scores = []
    for idx in (phase, other):
        movements = current_movements(site, idx)
        terms = [forecasts.get(item["to_edge"], {}) for item in movements]
        if not terms or any(not term.get("used") for term in terms):
            return None, "incomplete_candidate_movement_support"
        turns = {}
        for movement in movements:
            lane = movement["from_lane"]
            turns[lane] = turns.get(lane, 0) + 1
        scores.append(
            sum(
                t["slowdown_index"] / turns[m["from_lane"]]
                for t, m in zip(terms, movements, strict=True)
            )
        )
    delta = scores[0] - scores[1]
    return (delta, None) if abs(delta) >= threshold else (None, "common_or_small_phase_contrast")


class JunctionController(SignalController):
    def __init__(self, site, plan, policy, neighbours, edge_speeds, experiment, fault=None):
        super().__init__(site, plan, policy)
        self.neighbours = neighbours
        self.edge_speeds = edge_speeds
        self.experiment = experiment
        self.fault = fault

    def make_forecast(self, target_edges, manifest):
        if self.policy == "forecast-on":
            return Persistence(
                self.site,
                self.experiment["forecast"],
                {edge: self.edge_speeds[edge] for edge in target_edges},
            )
        return None

    def observe(self, actual):
        state = super().observe(actual)
        if state.time_s >= 60 and self.fault == "stale":
            return replace(state, sample_s=state.time_s - 1)
        if state.time_s >= 60 and self.fault == "missing-detector":
            lane = sorted(self.gate.incoming)[0]
            return replace(
                state,
                lanes={**state.lanes, lane: replace(state.lanes[lane], detectors_present=False)},
            )
        if self.fault == "forecast-unavailable":
            return replace(state, forecast={})
        return state

    def propose_policy(self, state):
        if self.fault == "policy-exception" and state.time_s >= 60:
            raise RuntimeError("injected policy exception")
        if self.policy in ("fixed", "actuated") or not active(state.lamps):
            return super().propose_policy(state)
        other = self.gate.next_green(state.phase)
        base = pressure(self.site, state.phase, state.lanes, {}, 0)
        alternate = pressure(self.site, other, state.lanes, {}, 0)
        if self.policy == "pressure":
            reason = "local_max_pressure"
        else:
            config = self.experiment["coordinate"]
            scores = []
            for phase in (state.phase, other):
                occupancies = [
                    state.lanes[row["to_lane"]].occupancy_pct / 100
                    for row in current_movements(self.site, phase)
                    if row["to_edge"] in self.neighbours
                ]
                scores.append(
                    max((max(0.0, x - config["threshold"]) for x in occupancies), default=0.0)
                )
            base -= scores[0] * config["max_penalty"]
            alternate -= scores[1] * config["max_penalty"]
            reason = "downstream_coordination"
            if self.policy == "forecast-on":
                delta, why = contrast(
                    self.site,
                    state.phase,
                    other,
                    state.forecast,
                    self.experiment["forecast"]["min_phase_contrast"],
                )
                if delta is None:
                    reason += ":" + why
                else:
                    base -= self.experiment["forecast"]["weight"] * delta
                    reason += ":persistence_h5_phase_contrast"
        native = self.gate.phases[state.phase]["duration_s"]
        return Proposal(bounded(native + 3 * (base - alternate), self.settings), reason)


class SignalNetwork:
    """Three local gates under one tick; a failed actual monitor stops the owner."""

    def __init__(self, controllers, disconnect_s=None):
        self.controllers = tuple(controllers)
        self.contexts = {}
        self.disconnect_s = disconnect_s

    def start(self, link, output, manifest):
        self.manifest = manifest
        self.link = link
        for controller in self.controllers:
            path = output / "junctions" / controller.id
            path.mkdir(parents=True, exist_ok=False)
            context = {**manifest, "signal_output": str(path)}
            self.contexts[controller.id] = context
            controller.start(link, path, context)

    def step(self, second):
        if second == self.disconnect_s:
            self.link.close(wait=False)
        for controller in self.controllers:
            try:
                controller.step(second)
            except Exception:
                self.manifest["signal_stop_reason"] = self.contexts[controller.id].get(
                    "signal_stop_reason", "junction_controller_failure"
                )
                raise

    def connection_lost(self, exc):
        self.manifest["signal_stop_reason"] = f"connection_failure:{type(exc).__name__}"
        for controller in self.controllers:
            if controller.id in self.contexts:
                controller.connection_lost(exc)

    def close(self):
        output = {}
        for controller in self.controllers:
            if controller.id in self.contexts:
                context = self.contexts[controller.id]
                controller.close(context)
                output[controller.id] = context["signal"]
        return output
