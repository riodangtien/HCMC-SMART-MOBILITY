"""One simulation controller session. Only approved duration changes reach TraCI."""

import json
import time
from collections import Counter
from dataclasses import asdict, replace
from pathlib import Path

import psutil
from traci.exceptions import FatalTraCIError

from services.signal_control.forecast import ForecastAdapter
from services.signal_control.network import active
from services.signal_control.observer import TrafficStateObserver
from services.signal_control.policies import propose
from services.signal_control.safety import (
    Approval,
    PhaseTransitionManager,
    Proposal,
    SafetyGate,
    SafetyViolation,
    State,
)


def append(stream, row):
    stream.write(json.dumps(row, allow_nan=False, separators=(",", ":"), sort_keys=True) + "\n")


class SignalController:
    def __init__(self, site, plan, policy, dataset=None, artifacts=None):
        self.site, self.plan, self.policy = site, plan, policy
        self.id = site["id"]
        self.settings = plan["settings"]
        self.gate = SafetyGate(site, self.settings, plan["network_sha256"])
        self.monitor = PhaseTransitionManager(site, self.settings)
        self.dataset, self.artifacts = dataset, artifacts
        self.streams = {}
        self.counts = Counter()
        self.latency = []
        self.work_s = 0.0
        self.rss = 0
        self.last_forecast = {}
        self.force_native = False
        self.last_spill = set()
        self.last_starvation = set()
        self.link = None
        self.on_progress = None

    def start(self, link, output, manifest):
        self.link = link
        self.manifest = manifest
        manifest.update(
            scenario_id="S0" if self.policy == "fixed" else "S1",
            control_policy=self.policy,
            control_junction=self.id,
            baseline_kind="synthetic_closed_loop",
            signal_protocol_sha256=self.plan["file_sha256"],
            signal_registry_id=self.plan["registry_id"],
        )
        for file in ("decisions", "signal-timeline", "closed-minutes"):
            self.streams[file] = (output / f"{file}.jsonl").open(
                "x", encoding="utf-8", newline="\n"
            )
        if manifest["network_sha256"] != self.plan["network_sha256"]:
            raise SafetyViolation("unexpected_graph_at_start")
        tls = link.trafficlight
        native = [
            logic
            for logic in tls.getAllProgramLogics(self.id)
            if logic.programID == self.site["program_id"]
        ]
        compiled = [(p.state, p.duration) for p in native[0].phases] if len(native) == 1 else []
        if compiled != [(p["state"], p["duration_s"]) for p in self.site["phases"]]:
            raise SafetyViolation("live_program_differs_from_audit")
        actual_links = [set(group) for group in tls.getControlledLinks(self.id)]
        expected_links = [
            {(r["from_lane"], r["to_lane"], r["via_lane"]) for r in links}
            for links in self.site["links"].values()
        ]
        if actual_links != expected_links:
            raise SafetyViolation("live_controlled_links_differ_from_audit")
        target_edges = {r["to_edge"] for links in self.site["links"].values() for r in links}
        self.forecast = self.make_forecast(target_edges, manifest)
        edges = self.forecast.required_edges() if self.forecast else target_edges
        # SUMO meanData density is per edge length, independent of lane count.
        from sumolib import net

        topology = net.readNet(str(Path(manifest["signal_bundle"]) / "network.net.xml"))
        lengths = {edge: topology.getEdge(edge).getLength() for edge in edges}
        self.observer = TrafficStateObserver(link, self.gate, edges, lengths)
        self.process = psutil.Process()
        self.rss = self.process.memory_info().rss
        self.observe_actual(0)

    def make_forecast(self, target_edges, manifest):
        if self.policy != "forecast-on":
            return None
        return ForecastAdapter(
            self.artifacts,
            self.dataset,
            self.plan["registry_id"],
            self.plan["network_sha256"],
            target_edges,
            manifest["demand"]["profile"],
        )

    def propose_policy(self, state):
        return propose(self.policy, state, self.gate)

    def observe_actual(self, second):
        tls = self.link.trafficlight
        phase = tls.getPhase(self.id)
        lamps = tls.getRedYellowGreenState(self.id)
        spent = tls.getSpentDuration(self.id)
        remaining = tls.getNextSwitch(self.id) - second
        state = State(
            second,
            second,
            self.manifest["network_sha256"],
            phase,
            spent,
            remaining,
            lamps,
            {},
            {},
            tls.getProgram(self.id),
        )
        append(
            self.streams["signal-timeline"],
            {
                "time_s": second,
                "phase": phase,
                "lamps": lamps,
                "program_id": state.program_id,
                "spent_s": spent,
                "remaining_s": remaining,
            },
        )
        self.monitor.verify(state)
        return state

    def observe(self, actual):
        sample = {
            edge: (
                item
                if 0 <= actual.time_s - item["as_of_s"] <= self.settings["forecast_ttl_s"]
                else {**item, "used": False, "reason": "forecast_stale"}
            )
            for edge, item in self.last_forecast.items()
        }
        return replace(actual, lanes=self.observer.observe(), forecast=sample)

    def apply_in_simulation(self, state, approval):
        if not isinstance(approval, Approval):
            raise TypeError("An approved duration is required.")
        if approval.remaining_s is None:
            return "native_timing"
        if not active(state.lamps):
            raise SafetyViolation("attempt_to_mutate_clearance")
        self.link.trafficlight.setPhaseDuration(self.id, approval.remaining_s)
        return "green_duration_adjusted"

    def log_decision(self, state, proposal, approval, execution, latency):
        self.latency.append(latency)
        self.counts["decisions"] += 1
        self.counts["fallbacks"] += int(approval.fallback)
        self.counts["rejected"] += int(not approval.accepted)
        self.counts["duration_writes"] += int(execution == "green_duration_adjusted")
        self.counts["forecast_support_decisions"] += int(
            any(item.get("used") for item in state.forecast.values())
        )
        self.counts["forecast_nonzero_decisions"] += int(
            any(
                item.get("used") and item.get("slowdown_index", 0) > 0
                for item in state.forecast.values()
            )
        )
        append(
            self.streams["decisions"],
            {
                "run_id": self.manifest["run_id"],
                "scenario_id": self.manifest["scenario_id"],
                "seed": self.manifest["seed"],
                "junction_id": self.id,
                "policy_id": self.policy,
                **asdict(state),
                "proposal": asdict(proposal),
                "approval": asdict(approval),
                "execution": execution,
                "fallback_reason": approval.reason if approval.fallback else None,
                "decision_latency_ms": latency,
            },
        )

    def _records(self, state):
        spill = {
            lane
            for lane in self.gate.outgoing
            if state.lanes[lane].occupancy_pct is not None
            and state.lanes[lane].occupancy_pct >= self.settings["spillback_occupancy_pct"]
        }
        starvation = {
            lane
            for lane in self.gate.incoming
            if state.lanes[lane].count
            and state.lanes[lane].waiting_s is not None
            and state.lanes[lane].waiting_s / state.lanes[lane].count
            >= self.settings["waiting_limit_s"]
        }
        self.counts["spillback_proxy_events"] += len(spill - self.last_spill)
        self.counts["starvation_wait_proxy_events"] += len(starvation - self.last_starvation)
        self.last_spill, self.last_starvation = spill, starvation

    def _decide(self, state, begin):
        self._records(state)
        failure = None
        plan = Proposal(None, "native_fixed_time")
        if self.policy != "fixed":
            failure = (
                "latched_native_fallback" if self.force_native else self.gate.data_problem(state)
            )
            if failure is None:
                try:
                    plan = self.propose_policy(state)
                except Exception as exc:
                    failure = f"policy_exception:{type(exc).__name__}"
        approval = self.gate.validate(state, plan, failure)
        if approval.fallback:
            self.force_native = True
        try:
            execution = self.apply_in_simulation(state, approval)
        except Exception as exc:
            self.log_decision(
                state,
                plan,
                approval,
                f"apply_failed:{type(exc).__name__}",
                (time.perf_counter() - begin) * 1000,
            )
            raise
        self.log_decision(state, plan, approval, execution, (time.perf_counter() - begin) * 1000)

    def step(self, second):
        begin = time.perf_counter()
        try:
            actual = self.observe_actual(second)
            closed = self.observer.tick(second)
            if closed is not None:
                if self.forecast and second % self.settings["forecast_period_s"] == 0:
                    try:
                        self.last_forecast = self.forecast.assess(closed, second)
                    except Exception as exc:
                        self.last_forecast = {
                            edge: {
                                "status": "UNAVAILABLE",
                                "used": False,
                                "as_of_s": second,
                                "reason": f"forecast_exception:{type(exc).__name__}",
                            }
                            for edge in self.forecast.targets
                        }
                append(
                    self.streams["closed-minutes"],
                    {"time_s": second, "metrics": closed, "forecasts": self.last_forecast},
                )
            if second % self.settings["period_s"] == 0:
                self._decide(self.observe(actual), begin)
            if second % 60 == 0:
                self.rss = max(self.rss, self.process.memory_info().rss)
            if self.on_progress is not None:
                self.on_progress(second)
        except SafetyViolation as exc:
            self.counts["safety_violations"] += 1
            self.manifest["signal_stop_reason"] = str(exc)
            raise
        except (FatalTraCIError, OSError) as exc:
            self.connection_lost(exc)
            raise
        finally:
            self.work_s += time.perf_counter() - begin

    def connection_lost(self, exc):
        self.counts["connection_failure"] = 1
        self.manifest["signal_stop_reason"] = f"connection_failure:{type(exc).__name__}"

    def close(self, manifest):
        for stream in self.streams.values():
            stream.close()
        latencies = sorted(self.latency)
        import math

        p95 = latencies[max(0, math.ceil(len(latencies) * 0.95) - 1)] if latencies else None
        forecast = getattr(self, "forecast", None)
        manifest["signal"] = {
            **dict(self.counts),
            "safety_violations": self.counts["safety_violations"],
            "phase_transitions": self.monitor.transitions,
            "max_red_service_gap_s": self.monitor.max_service_gap_s,
            "decision_latency_p95_ms": p95,
            "controller_work_s": self.work_s,
            "controller_rss_sampled_bytes": self.rss,
            "inference_calls": forecast.calls if forecast else 0,
            "inference_rows": forecast.rows if forecast else 0,
            "forecast_init_issue": forecast.failure if forecast else None,
            "snapshot_bytes": (Path(manifest["signal_output"]) / "snapshots.jsonl").stat().st_size
            if (Path(manifest["signal_output"]) / "snapshots.jsonl").exists()
            else 0,
        }
