"""Causal pre-trip scoring with explicit keep, route and time alternatives."""

import math
from dataclasses import asdict, dataclass

from services.routing.engine import EdgeCost, Prediction, RouteEngine
from services.simulation.demand import CLASS_BY_TYPE

ARMS = ("D0", "D1", "D2", "D3", "D4")


@dataclass(frozen=True)
class DepartureQuery:
    query_id: str
    trip_id: str
    origin: str
    destination: str
    vehicle_type: str
    original_s: float
    earliest_s: float
    latest_s: float
    as_of_s: float
    preferred_arrival_s: float | None
    max_detour: float
    mode: str
    participating: bool
    consent: bool
    network_version: str
    network_sha256: str
    forecast_version: str | None
    data_quality: str
    route_preference: str = "fastest"


@dataclass(frozen=True)
class Reference:
    graph_sha256: str
    version: str
    bin_s: int
    source_ids: tuple
    speeds: dict

    def for_time(self, departure):
        return self.speeds.get(str(int(departure) // self.bin_s * self.bin_s), {})


def valid_time(value):
    return type(value) in (float, int) and math.isfinite(value) and value >= 0


def candidates(query, offsets):
    """The original is retained even when the trip cannot shift."""
    start = max(query.earliest_s, query.as_of_s)
    return sorted(
        {
            round(query.original_s + offset * 60, 2)
            for offset in offsets
            if start <= round(query.original_s + offset * 60, 2) <= query.latest_s
        }
        | {query.original_s}
    )


def penalties(departure, original, arrival, preferred, metres, base_metres, weights):
    early = max(0.0, original - departure)
    late = max(0.0, departure - original)
    arrival_early = max(0.0, preferred - arrival) if preferred is not None else 0.0
    arrival_late = max(0.0, arrival - preferred) if preferred is not None else 0.0
    shift = early * weights["departure_early"] + late * weights["departure_late"]
    at_destination = (
        arrival_early * weights["arrival_early"] + arrival_late * weights["arrival_late"]
    )
    detour = max(0.0, metres - base_metres) * weights["detour_s_per_m"]
    return {
        "schedule_penalty_s": shift + at_destination,
        "departure_penalty_s": shift,
        "arrival_penalty_s": at_destination,
        "detour_penalty_s": detour,
        "arrival_early_s": arrival_early if preferred is not None else None,
        "arrival_late_s": arrival_late if preferred is not None else None,
    }


class Optimizer:
    def __init__(
        self, graph, vehicle_limits, plan, reference=None, forecast=None, closed=frozenset()
    ):
        self.graph = graph
        self.plan = plan
        self.reference = reference
        self.forecast = forecast
        self.closed = closed
        self.core = RouteEngine(graph, vehicle_limits, {"ttl_s": 60})
        self.cache = {}
        self.route_cache = {}

    def validate(self, q, path):
        if (
            not q.query_id
            or not q.trip_id
            or q.mode not in ARMS
            or q.route_preference != "fastest"
            or q.vehicle_type not in CLASS_BY_TYPE
            or q.data_quality not in ("SYNTHETIC", "PROVISIONAL")
            or type(q.participating) is not bool
            or type(q.consent) is not bool
            or not all(map(valid_time, (q.original_s, q.earliest_s, q.latest_s, q.as_of_s)))
            or (q.preferred_arrival_s is not None and not valid_time(q.preferred_arrival_s))
            or not q.earliest_s <= q.original_s <= q.latest_s
            or q.as_of_s > q.original_s
            or max(q.original_s - q.earliest_s, q.latest_s - q.original_s) > 1800 + 1e-7
            or not valid_time(q.max_detour)
            or not 1 <= q.max_detour <= 4
        ):
            raise ValueError("invalid_departure_query_or_past_origin")
        if (q.network_version, q.network_sha256) != (self.graph.version, self.graph.sha):
            raise ValueError("graph_identity_mismatch")
        if not path or path[0] != q.origin or path[-1] != q.destination:
            raise ValueError("original_route_od_mismatch")
        if self.graph.validate(path, CLASS_BY_TYPE[q.vehicle_type]):
            raise ValueError("illegal_original_route")

    def forecast_gate(self, q, t):
        f = self.forecast
        if q.mode != "D4":
            return "NOT_REQUESTED"
        if not isinstance(f, Prediction):
            return "UNAVAILABLE"
        if (
            q.network_version != "van-thanh-v2"
            or f.graph_sha256 != self.graph.sha
            or f.model_version != self.plan["histgb_registry"]
            or f.model_version != q.forecast_version
            or f.schema != "phase03c-histgb-closed-minute"
        ):
            return "IDENTITY_MISMATCH"
        if f.horizon_s != 300 or abs(t - (f.as_of_s + 300)) > 30:
            return "OUTSIDE_VERIFIED_H5"
        if not 0 <= q.as_of_s - f.as_of_s <= 60:
            return "STALE_OR_FUTURE"
        return "ELIGIBLE"

    def weights(self, q, t):
        gate = self.forecast_gate(q, t)
        ref = (
            self.reference
            if self.reference and self.reference.graph_sha256 == self.graph.sha
            else None
        )
        bin_start = int(t) // ref.bin_s * ref.bin_s if ref else None
        key = (q.vehicle_type, bin_start, gate)
        if key in self.cache:
            return self.cache[key], gate
        speeds = ref.for_time(t) if ref else {}
        edge_cost = {}
        for edge in self.graph.edges:
            base = self.core.freeflow(edge, q.vehicle_type)
            length = self.graph.length[edge]
            rec = self.forecast.records.get(edge, {}) if gate == "ELIGIBLE" else {}
            future = rec.get("speed_mps")
            speed = speeds.get(edge)
            if rec.get("supported") and valid_time(future) and 0 < future <= 45:
                edge_cost[edge] = EdgeCost(max(base, length / future), "histgb_h5", horizon_s=300)
            elif valid_time(speed) and speed > 0:
                cap = self.plan["reference"]["maximum_freeflow_multiple"]
                # Lower-tail exposure may bound a reference cost; no observed speed is invented.
                edge_cost[edge] = EdgeCost(
                    max(base, min(base * cap, length / speed)), "simulated_time_bin_reference"
                )
            else:
                edge_cost[edge] = EdgeCost(base, "freeflow", "edge_bin_unobserved")
        self.cache[key] = edge_cost
        return edge_cost, gate

    def score(self, q, path, t, cost, gate, base_length):
        distance = sum(self.graph.length[e] for e in path)
        exposed = {e for e in path if cost[e].source != "freeflow"}
        cover = sum(self.graph.length[e] for e in exposed) / distance
        estimate = sum(cost[e].seconds for e in path)
        penalty = penalties(
            t,
            q.original_s,
            t + estimate,
            q.preferred_arrival_s,
            distance,
            base_length,
            self.plan["weights"],
        )
        return {
            "departure_s": t,
            "route": list(path),
            "distance_m": distance,
            "travel_s": estimate,
            "arrival_s": t + estimate,
            "generalized_s": estimate + penalty["schedule_penalty_s"] + penalty["detour_penalty_s"],
            **penalty,
            "referenced_distance_fraction": cover,
            "forecast_availability": gate,
            "forecast_edges": sum(cost[e].source == "histgb_h5" for e in path),
            "freeflow_edges": sum(cost[e].source == "freeflow" for e in path),
            "uncertainty_status": "BLOCKED_UNCALIBRATED",
        }

    def optimize(self, q, path, rescheduled=None, *, route_locked=False):
        self.validate(q, path)
        if any(edge in self.closed for edge in path):
            return {
                "query": asdict(q),
                "status": "UNAVAILABLE",
                "reason": "original_path_closed",
                "baseline": None,
                "recommended": None,
                "candidates": [],
            }
        baseline_cost, gate = self.weights(q, q.original_s)
        length = sum(self.graph.length[e] for e in path)
        base = self.score(q, path, q.original_s, baseline_cost, gate, length)
        options = [base]
        eligible = q.participating and q.consent and q.mode != "D0"
        if eligible:
            cls = CLASS_BY_TYPE[q.vehicle_type]
            shift = q.mode in ("D2", "D3", "D4")
            route = q.mode in ("D1", "D3", "D4") and not route_locked
            times = candidates(q, self.plan["offsets_minutes"]) if shift else [q.original_s]
            for t in times:
                if t != q.original_s and rescheduled and not rescheduled(t):
                    continue
                cost, status = self.weights(q, t)
                paths = [path]
                if route:
                    key = (q.origin, q.destination, cls, q.vehicle_type, id(cost))
                    if key not in self.route_cache:
                        self.route_cache[key] = self.graph.candidates(
                            q.origin,
                            q.destination,
                            cls,
                            {e: c.seconds for e, c in cost.items()},
                            closed=self.closed,
                            k=2,
                        )
                    paths.extend(p for p in self.route_cache[key] if p != path)
                for proposed in paths:
                    if t == q.original_s and proposed == path:
                        continue
                    if sum(self.graph.length[e] for e in proposed) > q.max_detour * length:
                        continue
                    candidate = self.score(q, proposed, t, cost, status, length)
                    support = self.plan["reference"]
                    x, y = (
                        base["referenced_distance_fraction"],
                        candidate["referenced_distance_fraction"],
                    )
                    common = (
                        sum(
                            self.graph.length[e]
                            for e in proposed
                            if cost[e].source != "freeflow"
                            and baseline_cost[e].source != "freeflow"
                        )
                        / length
                    )
                    comparable = (
                        min(x, y) >= support["min_route_coverage"]
                        and abs(x - y) <= support["max_coverage_gap"]
                        and (proposed != path or common >= support["min_route_coverage"])
                    )
                    candidate["comparable_traffic"] = comparable
                    options.append(candidate)
        feasible = [
            o
            for o in options[1:]
            if o["comparable_traffic"]
            and base["travel_s"] - o["travel_s"] >= self.plan["minimum_travel_benefit_s"]
            and base["generalized_s"] - o["generalized_s"]
            >= self.plan["minimum_generalized_benefit_s"]
        ]
        best = (
            min(
                feasible,
                key=lambda o: (
                    o["generalized_s"],
                    abs(o["departure_s"] - q.original_s),
                    o["route"],
                ),
            )
            if feasible
            else base
        )
        reason = (
            "generalized_cost_improved"
            if feasible
            else "not_opted_in"
            if not eligible
            else "fixed_slot_or_no_alternative"
            if len(options) == 1
            else "insufficient_comparable_traffic"
            if not any(o["comparable_traffic"] for o in options[1:])
            else "no_minimum_net_improvement"
        )
        return {
            "query": asdict(q),
            "status": "RECOMMEND" if feasible else "KEEP_ORIGINAL",
            "original_departure_s": q.original_s,
            "recommended_departure_s": best["departure_s"],
            "shift_s": best["departure_s"] - q.original_s,
            "proposed_route": best["route"],
            "baseline_eta_s": base["arrival_s"],
            "recommended_eta_s": best["arrival_s"],
            "estimated_duration_s": best["travel_s"],
            "estimated_arrival_s": best["arrival_s"],
            "estimated_travel_benefit_s": base["travel_s"] - best["travel_s"] if feasible else 0.0,
            "estimated_generalized_benefit_s": base["generalized_s"] - best["generalized_s"]
            if feasible
            else 0.0,
            "schedule_penalty_s": best["schedule_penalty_s"],
            "uncertainty_status": best["uncertainty_status"],
            "forecast_availability": best["forecast_availability"],
            "fallback": bool(
                best["freeflow_edges"] or (q.mode == "D4" and not best["forecast_edges"])
            ),
            "reason": reason,
            "baseline": base,
            "recommended": best,
            "candidates": options,
        }
