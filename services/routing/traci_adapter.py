"""One SUMO connection; route changes only after validation and synthetic acceptance."""

import hashlib
import json
import time
from collections import Counter
from dataclasses import dataclass, field

from traci import constants as tc
from traci.exceptions import TraCIException

from services.routing.engine import Observation, Prediction, Query
from services.signal_control.observer import EDGE_VARS, Minute
from services.simulation.demand import CLASS_BY_TYPE


def cohort(seed, vehicle_id, participation, compliance):
    def draw(label):
        data = f"{seed}:{label}:{vehicle_id}".encode()
        return int.from_bytes(hashlib.sha256(data).digest()[:8], "big") / 2**64

    return draw("participation") < participation, draw("compliance") < compliance


def can_apply(
    vehicle, identifier, candidate, graph, cls, now, last, updates, config, closed, traversed
):
    route = tuple(vehicle.getRoute(identifier))
    current = vehicle.getRoadID(identifier)
    idx = vehicle.getRouteIndex(identifier)
    if now - last < config["cooldown_s"]:
        return "cooldown"
    if len(updates) >= config["max_successful_updates"]:
        return "update_limit"
    if not route or not candidate or candidate[-1] != route[-1]:
        return "destination_changed"
    if (
        not 0 <= idx < len(route)
        or current != candidate[0]
        or current != route[idx]
        or current.startswith(":")
    ):
        return "unsafe_current_edge"
    if vehicle.getStops(identifier):
        return "scheduled_stop_protected"
    if any(edge in traversed for edge in candidate[1:]) or candidate in updates:
        return "oscillation_protected"
    lane = vehicle.getLaneID(identifier)
    if graph.length[current] - vehicle.getLanePosition(identifier) < 12:
        return "too_close_to_junction"
    return graph.validate(candidate, cls, closed, lane) or graph.validate(
        (*traversed, *candidate), cls
    )


@dataclass
class TripState:
    kind: str
    participation: bool
    compliant: bool
    last_update: int = -10000
    policy_initialized: bool = False
    last_offer: int = -10000
    updates: list = field(default_factory=list)
    traversed: tuple = ()


def merge_prefix(previous, prefix):
    if prefix[: len(previous)] == previous:
        return prefix
    shared = next(
        (n for n in range(min(len(previous), len(prefix)), 0, -1) if previous[-n:] == prefix[:n]), 0
    )
    return (*previous, *prefix[shared:])


class LiveRouter:
    def __init__(self, router, plan, arm, demand, observed_edges, forecast=None):
        self.router = router
        self.plan = plan
        self.policy, self.participation, self.compliance = arm
        self.demand = demand
        self.forecast = forecast
        self.required = set(observed_edges)
        if forecast:
            self.required |= forecast.required_edges()
        self.observed = None
        self.predicted = None
        self.active = {}
        self.stats = Counter()
        self.forecast_inference_ms = []
        self.query_ms = []
        self.streams = {}
        self.baselines = {}

    def start(self, link, output, manifest):
        self.link = link
        self.manifest = manifest
        self.minutes = {
            edge: Minute() for edge in sorted(self.required) if edge in self.router.graph.edges
        }
        for edge in self.minutes:
            link.edge.subscribe(edge, (*EDGE_VARS, tc.LAST_STEP_VEHICLE_HALTING_NUMBER))
        for stream in ("route-events", "routing-forecasts", "observation-minutes"):
            self.streams[stream] = (output / (stream + ".jsonl")).open(
                "x", encoding="utf-8", newline="\n"
            )

    def record(self, stream, content):
        self.streams[stream].write(json.dumps(content, sort_keys=True, allow_nan=False) + "\n")

    def step(self, second):
        self.observe(second)
        for identifier in self.link.simulation.getDepartedIDList():
            kind = self.demand[identifier]["kind"]
            p, c = cohort(self.manifest["seed"], identifier, self.participation, self.compliance)
            self.active[identifier] = TripState(kind, p, c)
            self.record(
                "route-events",
                {
                    "kind": "joined",
                    "vehicle": identifier,
                    "time_s": second,
                    "participant": p,
                    "compliance_draw": c,
                },
            )
        arrived = set(self.link.simulation.getArrivedIDList())
        for identifier in arrived:
            self.active.pop(identifier, None)
        for identifier, state in list(self.active.items()):
            if state.policy_initialized and (
                not state.participation
                or self.policy not in ("R2", "R3")
                or second % self.plan["decision_period_s"]
                or second - state.last_update < self.plan["cooldown_s"]
            ):
                continue
            try:
                self.decide(second, identifier, state)
            except TraCIException as exc:
                self.stats["traci_rejected"] += 1
                self.record(
                    "route-events",
                    {
                        "kind": "traci_rejected",
                        "vehicle": identifier,
                        "time_s": second,
                        "reason": type(exc).__name__,
                    },
                )

    def observe(self, second):
        readings = self.link.edge.getAllSubscriptionResults()
        for edge, window in self.minutes.items():
            window.append(readings.get(edge, {}))
        if second % self.plan["snapshot_period_s"]:
            return
        graph = self.router.graph
        closed = {edge: window.close(graph.length[edge]) for edge, window in self.minutes.items()}
        speeds = {edge: row["speed_mps"] for edge, row in closed.items() if row is not None}
        self.observed = Observation(second, graph.sha, speeds)
        queues = {edge: row.get(tc.LAST_STEP_VEHICLE_NUMBER) for edge, row in readings.items()}
        halted = {
            edge: row.get(tc.LAST_STEP_VEHICLE_HALTING_NUMBER) for edge, row in readings.items()
        }
        self.record(
            "observation-minutes",
            {
                "time_s": second,
                "speeds": speeds,
                "vehicle_count_at_close": queues,
                "halted_at_close": halted,
            },
        )
        if self.forecast:
            begin = time.perf_counter()
            raw = self.forecast.assess(closed, second)
            self.forecast_inference_ms.append((time.perf_counter() - begin) * 1000)
            horizon = self.plan["horizon_s"]
            records = {}
            for edge, item in raw.items():
                speed = item.get("h5_mps" if horizon == 300 else "h15_mps")
                supported = (
                    item.get("used", False)
                    if horizon == 300
                    else item.get("h15_status") == "AVAILABLE" and item.get("inside_train_envelope")
                )
                records[edge] = {
                    "speed_mps": speed,
                    "supported": bool(supported),
                    "reason": item.get("reason"),
                }
            self.predicted = Prediction(
                second,
                graph.sha,
                self.router.trusted_model,
                "phase03c-histgb-closed-minute",
                horizon,
                records,
            )
            self.stats["forecast_batches"] += 1
            self.stats["forecast_edge_opportunities"] += len(records)
            self.stats["forecast_supported_edges"] += sum(
                item["supported"] for item in records.values()
            )
            self.record(
                "routing-forecasts", {"time_s": second, "horizon_s": horizon, "edges": records}
            )

    def baseline(self, start, end, cls, kind, policy, lane):
        key = (start, end, cls, kind, policy, lane)
        if key in self.baselines:
            return self.baselines[key]
        graph = self.router.graph
        costs = (
            graph.length
            if policy == "R0"
            else {edge: self.router.freeflow(edge, kind) for edge in graph.edges}
        )
        paths = graph.candidates(start, end, cls, costs, lane=lane, k=1)
        self.baselines[key] = paths[0] if paths else None
        return self.baselines[key]

    def decide(self, second, identifier, state):
        vehicle = self.link.vehicle
        full = tuple(vehicle.getRoute(identifier))
        index = vehicle.getRouteIndex(identifier)
        if not 0 <= index < len(full):
            return
        remaining = full[index:]
        traversed = merge_prefix(state.traversed, full[:index])
        current = vehicle.getRoadID(identifier)
        graph = self.router.graph
        if not remaining or remaining[0] != current or current not in graph.edges:
            return
        kind = state.kind
        cls = CLASS_BY_TYPE[kind]
        target = self.demand[identifier]["path"][-1]
        lane = vehicle.getLaneID(identifier)
        position = vehicle.getLanePosition(identifier)
        fraction = min(1, max(0, 1 - position / graph.length[current]))
        initial = not state.policy_initialized
        if not initial and second - state.last_offer < self.plan["cooldown_s"]:
            return
        policy = ("R0" if self.policy == "R0" else "R1") if initial else self.policy
        query = Query(
            f"{identifier}-{second}",
            current,
            target,
            second,
            kind,
            policy,
            graph.version,
            graph.sha,
            self.observed.as_of_s if self.observed else None,
            self.router.trusted_model,
            ("road",),
            self.plan["max_detour"],
            self.manifest["data_quality"],
        )
        before = time.perf_counter()
        if initial:
            candidate = self.baseline(current, target, cls, kind, policy, lane)
            state.policy_initialized = True
        else:
            result = self.router.recommend(
                query, self.observed, self.predicted, k=1, lane=lane, horizon=self.plan["horizon_s"]
            )
            candidate = (
                next(
                    (
                        tuple(r["edges"])
                        for r in result["routes"]
                        if r["route_id"] == result["selected_route_id"]
                    ),
                    None,
                )
                if result["routes"]
                else None
            )
        self.query_ms.append((time.perf_counter() - before) * 1000)
        details, closed = self.router.costs(
            query, self.observed, self.predicted, self.plan["horizon_s"]
        )
        original = self.router.summarize(query, remaining, details, fraction)
        proposed = self.router.summarize(query, candidate, details, fraction) if candidate else None
        reason = "same_or_unreachable"
        applied = False
        if candidate and candidate != remaining:
            reason = can_apply(
                vehicle,
                identifier,
                candidate,
                graph,
                cls,
                second,
                state.last_update,
                tuple(state.updates),
                self.plan,
                closed,
                traversed,
            )
            if not reason and not initial:
                if original["eta_s"] - proposed["eta_s"] < self.plan["min_improvement_s"]:
                    reason = "below_improvement_threshold"
                else:
                    state.last_offer = second
                    self.stats["offers"] += 1
                    if not state.compliant:
                        reason = "declined"
            if not reason:
                try:
                    vehicle.setRoute(identifier, list(candidate))
                except TraCIException:
                    reason = "sumo_rejected_route"
                    self.stats["rejected_updates"] += 1
                else:
                    actual = tuple(
                        vehicle.getRoute(identifier)[vehicle.getRouteIndex(identifier) :]
                    )
                    if actual != candidate:
                        raise RuntimeError("unsafe_route_application_mismatch")
                    state.traversed = traversed
                    applied = True
                    reason = "baseline_assigned" if initial else "applied"
                    if not initial:
                        state.last_update = second
                        state.updates.append(candidate)
                        self.stats["reroutes"] += 1
        # Log forecasts used in the proposed route even if a user declines the offer.
        chosen = proposed if applied else original
        for source, count in (proposed or original)["sources"].items():
            self.stats[f"proposed_edges_{policy}_{source}"] += count
        self.record(
            "route-events",
            {
                "kind": "initial_eta" if initial else "update_eta",
                "vehicle": identifier,
                "time_s": second,
                "query": query.query_id,
                "policy": policy,
                "reason": reason,
                "current_edge": current,
                "destination": target,
                "actual_edges": chosen["edges"],
                "actual_distance_m": chosen["distance_m"] - position,
                "proposed_edges": list(candidate) if candidate else None,
                "applied": applied,
                "arrival_estimate_s": chosen["arrival_s"],
                "delta_s": original["eta_s"] - proposed["eta_s"] if proposed else None,
                "sources": (proposed or original)["sources"],
                "cost_items": (proposed or original)["edge_costs"],
            },
        )
        self.stats[f"reason_{reason}"] += 1

    def connection_lost(self, exc):
        self.manifest["signal_stop_reason"] = f"routing_connection_failure:{type(exc).__name__}"
        if "route-events" in self.streams:
            self.record("route-events", {"kind": "connection_lost", "reason": type(exc).__name__})

    def close(self):
        for stream in self.streams.values():
            stream.close()
