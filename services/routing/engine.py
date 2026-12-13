"""Causal routing costs and recommendations for fictional road journeys."""

import hashlib
import math
from collections import Counter
from dataclasses import asdict, dataclass

from services.simulation.demand import CLASS_BY_TYPE

POLICIES = ("R0", "R1", "R2", "R3")
QUALITIES = ("PROVISIONAL", "SYNTHETIC")


@dataclass(frozen=True)
class Query:
    query_id: str
    origin_edge: str
    destination_edge: str
    departure_s: int
    vehicle_type: str
    policy: str
    network_version: str
    network_sha256: str
    snapshot_s: int | None
    forecast_version: str | None
    travel_modes: tuple[str, ...]
    max_detour: float
    data_quality: str
    scenario_id: str = "S2-ROUTING-PILOT"
    preference: str = "fastest"


@dataclass(frozen=True)
class Observation:
    as_of_s: int
    graph_sha256: str
    speeds: dict[str, float]
    closed: frozenset[str] = frozenset()


@dataclass(frozen=True)
class Prediction:
    as_of_s: int
    graph_sha256: str
    model_version: str
    schema: str
    horizon_s: int
    records: dict


@dataclass(frozen=True)
class EdgeCost:
    seconds: float
    source: str
    reason: str | None = None
    horizon_s: int | None = None


class RouteEngine:
    def __init__(self, graph, max_speed, config, trusted_model=None):
        self.graph = graph
        self.max_speed = max_speed
        self.config = config
        self.trusted_model = trusted_model
        self.cache = {}
        self.distance_cache = {}

    def validate(self, query):
        if (
            not query.query_id
            or query.vehicle_type not in CLASS_BY_TYPE
            or query.policy not in POLICIES
            or query.scenario_id != "S2-ROUTING-PILOT"
            or query.preference not in ("fastest", "greenest", "reliable")
            or tuple(query.travel_modes) != ("road",)
            or query.data_quality not in QUALITIES
            or type(query.departure_s) is not int
            or query.departure_s < 0
            or (
                query.snapshot_s is not None
                and (type(query.snapshot_s) is not int or query.snapshot_s < 0)
            )
            or type(query.max_detour) not in (int, float)
            or not 1 <= query.max_detour <= 4
        ):
            raise ValueError("invalid_routing_query")
        if (query.network_version, query.network_sha256) != (self.graph.version, self.graph.sha):
            raise ValueError("graph_version_mismatch")
        if (
            query.origin_edge not in self.graph.edges
            or query.destination_edge not in self.graph.edges
        ):
            raise ValueError("unknown_endpoint")

    def fallback_reason(self, query, observed, predicted, horizon):
        if not predicted or not self.trusted_model:
            return "forecast_unavailable"
        if (
            predicted.graph_sha256 != self.graph.sha
            or predicted.model_version != self.trusted_model
            or query.forecast_version != self.trusted_model
            or predicted.schema != "phase03c-histgb-closed-minute"
        ):
            return "forecast_identity_mismatch"
        if predicted.horizon_s != horizon or horizon not in (300, 900):
            return "forecast_horizon_mismatch"
        age = query.departure_s - predicted.as_of_s
        if (
            not 0 <= age <= self.config["ttl_s"]
            or not observed
            or predicted.as_of_s != observed.as_of_s
        ):
            return "forecast_stale_or_future"
        return None

    def freeflow(self, edge, kind):
        return self.graph.length[edge] / min(self.max_speed[kind], self.graph.speed[edge])

    def costs(self, query, observed=None, predicted=None, horizon=300):
        self.validate(query)
        valid = (
            observed is not None
            and observed.graph_sha256 == self.graph.sha
            and observed.as_of_s == query.snapshot_s
            and 0 <= query.departure_s - observed.as_of_s <= self.config["ttl_s"]
        )
        actual = observed.speeds if valid else {}
        closure = (
            observed.closed
            if observed
            and observed.graph_sha256 == self.graph.sha
            and observed.as_of_s <= query.departure_s
            else frozenset()
        )
        forecast_error = self.fallback_reason(
            query, observed if valid else None, predicted, horizon
        )
        cache_key = (
            query.vehicle_type,
            query.policy,
            valid,
            id(observed),
            id(predicted),
            forecast_error,
            horizon,
        )
        if cache_key in self.cache:
            return self.cache[cache_key][2]
        result = {}
        for edge in self.graph.edges:
            base = self.freeflow(edge, query.vehicle_type)
            cap = self.graph.length[edge] / base
            now = actual.get(edge)
            reason = forecast_error if query.policy == "R3" else None
            if query.policy == "R3" and reason is None:
                rec = predicted.records.get(edge, {})
                speed = rec.get("speed_mps")
                if (
                    rec.get("supported")
                    and speed is not None
                    and math.isfinite(speed)
                    and 0 < speed <= 45
                ):
                    result[edge] = EdgeCost(
                        self.graph.length[edge] / min(speed, cap), "histgb", horizon_s=horizon
                    )
                    continue
                reason = rec.get("reason") or "forecast_edge_unsupported"
            if query.policy in ("R2", "R3") and now is not None and math.isfinite(now) and now >= 0:
                result[edge] = (
                    EdgeCost(self.graph.length[edge] / min(now, cap), "observed", reason)
                    if now
                    else EdgeCost(
                        base + self.config["stopped_penalty_s"],
                        "observed_stopped_proxy",
                        reason or "zero_speed_censored",
                    )
                )
            else:
                missing = "snapshot_missing_stale_or_future" if not valid else "observation_absent"
                result[edge] = EdgeCost(
                    base, "freeflow", reason or (missing if query.policy in ("R2", "R3") else None)
                )
        response = (result, closure)
        if len(self.cache) >= 40:
            self.cache.clear()
        self.cache[cache_key] = observed, predicted, response
        return response

    def recommend(self, query, observed=None, predicted=None, *, k=5, lane=None, horizon=300):
        details, closure = self.costs(query, observed, predicted, horizon)
        cls = CLASS_BY_TYPE[query.vehicle_type]
        start, end = query.origin_edge, query.destination_edge
        graph = self.graph
        distance_key = start, end, cls, closure, lane
        if distance_key not in self.distance_cache:
            if len(self.distance_cache) >= 4096:
                self.distance_cache.clear()
            self.distance_cache[distance_key] = graph.candidates(
                start,
                end,
                cls,
                graph.length,
                closed=closure,
                lane=lane,
                k=1,
            )
        distance = self.distance_cache[distance_key]
        if not distance:
            return {"query": asdict(query), "status": "UNREACHABLE", "routes": [], "options": {}}
        limit = sum(graph.length[e] for e in distance[0]) * query.max_detour
        eta_score = {edge: cost.seconds for edge, cost in details.items()}
        weights = graph.length if query.policy == "R0" else eta_score
        if query.policy == "R0" and k == 1:
            ranking = distance
        else:
            ranking = graph.candidates(start, end, cls, weights, closed=closure, lane=lane, k=k)
            if k == 1 and ranking and sum(graph.length[e] for e in ranking[0]) > limit + 1e-6:
                ranking = graph.candidates(start, end, cls, weights, closed=closure, lane=lane, k=3)
        valid = [p for p in ranking if sum(graph.length[e] for e in p) <= limit + 1e-6]
        if distance[0] not in valid and (k > 1 or not valid):
            valid.append(distance[0])
        routes = [self.summarize(query, path, details) for path in valid]
        fastest = min(
            routes, key=lambda item: (item["eta_s"], item["distance_m"], item["route_id"])
        )
        green = min(routes, key=lambda item: (item["distance_m"], item["eta_s"], item["route_id"]))
        options = {
            "fastest": {
                "status": "AVAILABLE",
                "route_id": fastest["route_id"],
                "reason": "lowest_estimated_time_in_candidates",
            },
            "reliable": {
                "status": "BLOCKED",
                "route_id": None,
                "reason": "travel_time_uncertainty_not_calibrated",
            },
            "greenest": {
                "status": "PROXY",
                "route_id": green["route_id"],
                "reason": "distance_only_no_emissions_claim",
            },
        }
        preference = options[query.preference]
        picked = (
            routes[0]["route_id"]
            if query.policy == "R0" and query.preference == "fastest"
            else preference["route_id"]
        )
        return {
            "query": asdict(query),
            "status": "OK",
            "routes": routes,
            "options": options,
            "selected_route_id": picked,
            "detour_limit_m": limit,
            "candidate_scope": "bounded_yen_search",
        }

    def summarize(self, query, path, details, remaining_fraction=1):
        edge_costs = [{"edge_id": edge, **asdict(details[edge])} for edge in path]
        if edge_costs:
            edge_costs[0]["seconds"] *= remaining_fraction
        horizon = sorted({row["horizon_s"] for row in edge_costs if row["horizon_s"]})
        sources = dict(Counter(row["source"] for row in edge_costs))
        eta = sum(row["seconds"] for row in edge_costs)
        route_id = hashlib.sha256((self.graph.sha + "|" + "|".join(path)).encode()).hexdigest()[:20]
        return {
            "route_id": "route-" + route_id,
            "edges": list(path),
            "distance_m": sum(self.graph.length[e] for e in path),
            "eta_s": eta,
            "arrival_s": query.departure_s + eta,
            "horizons_s": horizon,
            "uncertainty_s": None,
            "data_quality": query.data_quality,
            "network_version": self.graph.version,
            "network_sha256": self.graph.sha,
            "model_version": query.forecast_version if horizon else None,
            "edge_costs": edge_costs,
            "sources": sources,
            "fallback_edges": sum(row["reason"] is not None for row in edge_costs),
        }
