"""Thin adapters around the pinned traffic services."""

import math
import re
import threading
import xml.etree.ElementTree as ET
from datetime import UTC, datetime, timedelta
from functools import lru_cache

import sumolib

from scripts import run_phase03e1 as route_runner
from scripts import run_phase03e2 as departure_runner
from scripts.run_smoke import sumo_binary
from services.ai_engine.advanced_inference import MODEL_VERSION, ForecastEngine, verify_registry
from services.backend.quality import quality_eta
from services.backend.store import ServiceError
from services.departure.optimizer import DepartureQuery, Optimizer
from services.dpla.network import PLAN as FIXTURE_PLAN
from services.routing.engine import Observation, Prediction, Query, RouteEngine
from services.simulation.demand import load_inputs
from services.unified.catalog import BLOCKED, CATALOG, FIXTURE, V2, states
from services.unified.common import (
    FORECAST_DATA,
    FORECAST_MODELS,
    PLAN,
    ROOT,
    V2_NETWORK,
    lines,
    read,
    sha256,
    verify_files,
)
from services.unified.contracts import forecast_error
from services.unified.orchestrator import REFERENCE_SHA256, Blocked, Request, validate

# The registered V2 net was built without --output.street-names; names come from the
# OSM extract it was built from, matched by way id (edge "-191666381#0" -> way 191666381).
OSM_SOURCE = ROOT / "datasets/raw/van-thanh.osm.xml"


@lru_cache(maxsize=2)
def osm_names(path):
    names = {}
    try:
        for _, el in ET.iterparse(path, events=("end",)):
            if el.tag == "way":
                for tag in el.iter("tag"):
                    if tag.get("k") == "name" and tag.get("v"):
                        names[el.get("id")] = tag.get("v")
                el.clear()
            elif el.tag == "node":
                el.clear()
    except (OSError, ET.ParseError):
        return {}
    return names


def way_id(edge_id):
    m = re.match(r"^-?(\d+)", edge_id)
    return m.group(1) if m else None


def free_flow_s(route):
    eta = route.get("eta_s")
    if set(route.get("sources", ())) != {"freeflow"} or not isinstance(eta, (int, float)):
        return None
    return eta if math.isfinite(eta) and eta >= 0 else None


class Domain:
    def __init__(self, settings):
        self.s = settings
        self.plan = read(PLAN)
        self.route_plan = read(route_runner.PLAN)
        self.departure_plan = read(departure_runner.PLAN)
        self._engine = None
        self._engine_lock = threading.Lock()
        self.vehicle_limits = {k: v["maxSpeed"] for k, v in load_inputs()[0].items()}
        self.graph = lru_cache(maxsize=2)(self.graph)
        self.geometry = lru_cache(maxsize=16)(self.geometry)

    def bundle(self, network):
        if network not in (V2, FIXTURE):
            raise ServiceError("NETWORK_NOT_FOUND", 404)
        folder = V2_NETWORK if network == V2 else self.s.fixture
        field = "van_thanh_sha256" if network == V2 else "dpla_lab_sha256"
        try:
            actual = sha256(folder / "network.net.xml")
            if actual != self.plan[field]:
                raise ServiceError("NETWORK_CHECKSUM_MISMATCH", 503)
        except OSError as exc:
            raise ServiceError("NETWORK_ARTIFACT_UNAVAILABLE", 503) from exc
        return folder, actual

    def model_registry(self):
        pin = self.plan["pinned_forecast_registry"]
        try:
            registry = verify_registry(FORECAST_MODELS, pin)
            verify_files(FORECAST_MODELS, registry["artifact_manifest"])
            meta = FORECAST_DATA / "dataset.json"
            if (
                sha256(meta) != registry["dataset_metadata_sha256"]
                or registry["graph_sha256"] != self.plan["van_thanh_sha256"]
            ):
                raise ValueError("MODEL_LINEAGE_MISMATCH")
            return registry
        except (OSError, ValueError, KeyError) as exc:
            raise ServiceError("FORECAST_REGISTRY_UNAVAILABLE", 503) from exc

    def references(self):
        try:
            return self.s.reference.is_file() and sha256(self.s.reference) == REFERENCE_SHA256
        except OSError:
            return False

    def readiness(self):
        dependencies = {}
        for name, check in (
            ("v2_network", lambda: self.bundle(V2)),
            ("fixture_network", lambda: self.bundle(FIXTURE)),
            ("forecast_registry", self.model_registry),
            ("sumo", lambda: __import__("pathlib").Path(sumo_binary("sumo")).is_file()),
            ("departure_reference", self.references),
        ):
            try:
                dependencies[name] = bool(check())
            except (ServiceError, OSError):
                dependencies[name] = False
        return dependencies

    def catalog(self):
        deps = self.readiness()
        catalog = []
        for key, spec in CATALOG.items():
            fixture = spec.network == FIXTURE
            required = ["fixture_network" if fixture else "v2_network", "sumo"]
            if spec.departure == "D3":
                required.append("departure_reference")
            reason = next((d.upper() + "_UNAVAILABLE" for d in required if not deps[d]), None)
            if key == "S3-FIXTURE" and not self.s.research_mode:
                reason = "RESEARCH_MODE_DISABLED"
            catalog.append(
                {
                    "scenario_id": key,
                    "network_id": spec.network,
                    "available": reason is None,
                    "reason": reason,
                    "loads": ["low", "peak", "surge"] if fixture else ["low", "pilot"],
                    "forecasts": ["off", "h5", "h15"]
                    if spec.routing == "closed-minute-router" and deps["forecast_registry"]
                    else ["off"],
                    "required_dependencies": required,
                    "modules": states(spec, "off"),
                    "policy_version": self.policy(spec),
                    "data_class": "SYNTHETIC" if fixture else "PROVISIONAL",
                }
            )
        return {
            "schema_version": 1,
            "scenarios": catalog,
            "blocked": [{"scenario_id": s, "reason": "RESEARCH_SCOPE_BLOCKED"} for s in BLOCKED],
        }

    @staticmethod
    def policy(spec):
        return (
            read(FIXTURE_PLAN)["primary"]["dpla_policy"] if spec.dpla != "DISABLED" else spec.signal
        )

    def admit(self, payload):
        spec = CATALOG.get(payload.scenario_id)
        if spec is None or spec.network != payload.network_id:
            raise ServiceError(
                "SCENARIO_BLOCKED"
                if payload.scenario_id in BLOCKED
                else "NETWORK_SCENARIO_MISMATCH",
                422,
            )
        if not self.s.research_mode and spec.dpla != "DISABLED":
            raise ServiceError("RESEARCH_MODE_DISABLED", 422)
        if payload.policy_version is not None and payload.policy_version != self.policy(spec):
            raise ServiceError("POLICY_VERSION_MISMATCH", 422)
        folder, _ = self.bundle(payload.network_id)
        if not self.readiness()["sumo"]:
            raise ServiceError("SUMO_UNAVAILABLE", 503)
        req = Request(
            "validate",
            payload.scenario_id,
            payload.network_id,
            payload.seed,
            payload.load,
            payload.forecast,
            payload.model_version,
        )
        try:
            validate(req, self.plan, folder, self.s.reference)
        except Blocked as exc:
            err = str(exc)
            raise ServiceError(err, 503 if err.endswith("_UNAVAILABLE") else 422) from exc

    def models(self):
        r = self.model_registry()
        return [
            {
                "model_id": r["model_id"],
                "version": MODEL_VERSION,
                "registry_id": r["registry_id"],
                "network_id": V2,
                "network_sha256": r["graph_sha256"],
                "horizons_s": [300, 900],
                "dataset_version": r["data_version"],
                "status": "AVAILABLE",
            },
            {"model_id": "traffic-state-classifier-histgb", "status": "RESEARCH_CANDIDATE_ONLY"},
            *[
                {"model_id": name, "status": "ARCHIVED_COMPARATOR"}
                for name in ("lstm", "stgcn", "arima")
            ],
            {"model_id": "extended-horizons", "horizons_s": [1800, 3600], "status": "BLOCKED"},
        ]

    def forecast(self, q):
        output = {
            "source": q.data_source,
            "horizon_s": q.horizon_s,
            "edge_id": q.edge_id,
            "network_sha256": q.network_sha256,
            "target_s": q.target_s,
            "sim_time_s": q.as_of_s,
            "speed_mps": None,
            "quality_status": "UNAVAILABLE",
            "coverage": 0,
            "fallback": False,
            "uncertainty_s": None,
        }
        if q.network_id != V2 or q.registry_id != self.plan["pinned_forecast_registry"]:
            return output | {"reason": "MODEL_OR_NETWORK_MISMATCH"}
        _, sha = self.bundle(V2)
        err = forecast_error(
            sha,
            q.network_sha256,
            q.horizon_s,
            q.feature_end_s,
            q.issued_at_s,
            q.as_of_s,
            q.target_s,
        )
        if err:
            return output | {"reason": err}
        registry = self.model_registry()
        with self._engine_lock:
            if self._engine is None:
                self._engine = ForecastEngine.load(
                    FORECAST_MODELS, registry_id=registry["registry_id"], trusted_local=True
                )
            synthetic_base = datetime(2000, 1, 1, 15, tzinfo=UTC)
            pred = self._engine.predict(
                {
                    "model_version": MODEL_VERSION,
                    "data_version": registry["data_version"],
                    "graph_sha256": sha,
                    "edge_id": q.edge_id,
                    "horizon_s": q.horizon_s,
                    "feature_end": (
                        synthetic_base + timedelta(seconds=q.feature_end_s)
                    ).isoformat(),
                    "as_of": (synthetic_base + timedelta(seconds=q.as_of_s)).isoformat(),
                    "features": q.features,
                }
            )
        return (
            output
            | {
                k: pred[k]
                for k in ("reason", "speed_mps", "model_id", "model_version", "data_version")
            }
            | {
                "quality_status": pred["status"],
                "coverage": int(pred["status"] == "AVAILABLE"),
                "fallback": pred["status"] == "FALLBACK",
            }
        )

    def graph(self, folder, sha):
        return route_runner.load_graph(folder, V2, self.route_plan)

    def city_graph(self, network, expected):
        if network != V2:
            raise ServiceError("PRODUCT_ROUTER_NETWORK_UNSUPPORTED", 422)
        folder, sha = self.bundle(network)
        if expected != sha:
            raise ServiceError("NETWORK_HASH_MISMATCH", 422)
        return self.graph(folder, sha), sha

    def routing(self, q, context=None):
        graph, sha = self.city_graph(q.network_id, q.network_sha256)
        plan = self.route_plan
        observed = predicted = None
        horizon = 300
        model = plan["histgb_registry"]
        if context is not None:
            run, m = context
            if m["network_sha256"] != sha:
                raise ServiceError("RUN_NETWORK_MISMATCH", 422)
            native = run / "raw"
            src = native / "observation-minutes.jsonl"
            if src.is_file():
                minute = next(
                    (r for r in reversed(list(lines(src))) if r["time_s"] <= q.departure_s), None
                )
                if minute:
                    observed = Observation(minute["time_s"], sha, minute["speeds"])
                    path = native / "routing-forecasts.jsonl"
                    if path.is_file() and m.get("model_version") == model:
                        row = next(
                            (r for r in lines(path) if r["time_s"] == observed.as_of_s), None
                        )
                        if row:
                            horizon = row["horizon_s"]
                            predicted = Prediction(
                                row["time_s"],
                                sha,
                                model,
                                "phase03c-histgb-closed-minute",
                                horizon,
                                row["edges"],
                            )
        engine = RouteEngine(graph, self.vehicle_limits, plan["policy"], model)
        query = Query(
            "api-synthetic",
            q.origin_edge,
            q.destination_edge,
            q.departure_s,
            q.vehicle_type,
            q.policy,
            V2,
            sha,
            observed.as_of_s if observed else None,
            model if predicted else None,
            ("road",),
            plan["policy"]["max_detour"],
            "PROVISIONAL",
            preference=q.preference,
        )
        try:
            result = engine.recommend(query, observed, predicted, k=3, horizon=horizon)
        except ValueError as exc:
            raise ServiceError("INVALID_ROUTE_QUERY", 422) from exc
        routes = []
        cutoff = plan["networks"][V2]["cutoff_s"]
        for route in result["routes"]:
            eta, reason = quality_eta(route, graph, departure_s=q.departure_s, cutoff_s=cutoff)
            routes.append(
                {
                    k: route[k]
                    for k in ("route_id", "edges", "distance_m", "sources", "fallback_edges")
                }
                | {
                    "eta_s": eta,
                    "eta_interval_s": None,
                    "eta_status": "AVAILABLE" if reason is None else "ETA_UNAVAILABLE",
                    "reason": reason,
                    "estimate_source": "FREE_FLOW_PROXY"
                    if set(route["sources"]) == {"freeflow"}
                    else "SIMULATED_COST",
                    # travel time on empty roads: a lower bound, shown when no calibrated ETA
                    "free_flow_s": free_flow_s(route),
                }
            )
        maybe_selected = next(
            (r for r in routes if r["route_id"] == result.get("selected_route_id")), None
        )
        options = result.get("options", {})
        if any(r["eta_s"] is None for r in routes) and "fastest" in options:
            options["fastest"] = {
                "status": "UNAVAILABLE",
                "route_id": None,
                "reason": "ETA_UNAVAILABLE",
            }
        return {
            "status": result["status"],
            "routes": routes,
            "options": options,
            "selected_route_id": maybe_selected["route_id"]
            if (
                maybe_selected
                and (q.preference != "fastest" or options["fastest"]["status"] == "AVAILABLE")
            )
            else None,
            "network_sha256": sha,
            "data_class": "PROVISIONAL",
            "eta_interval_s": None,
            "source": "RECORDED_REPLAY" if context else "REGISTERED_SIMULATION_NETWORK",
            "forecast_available": predicted is not None
            and any("histgb" in r["sources"] for r in routes),
            "fallback": q.policy != "R1" and any(r["fallback_edges"] for r in routes),
        }

    def departure(self, q, consent):
        graph, sha = self.city_graph(q.network_id, q.network_sha256)
        if q.mode == "D4":
            return {
                "status": "BLOCKED",
                "reason": "D4_FORECAST_ASSISTED_BLOCKED",
                "eta_interval_s": None,
            }
        if q.mode != "D0" and not self.references():
            raise ServiceError("DEPARTURE_REFERENCE_UNAVAILABLE", 503)
        plan = self.departure_plan
        reference = (
            departure_runner.reference(self.s.reference, graph, plan) if self.references() else None
        )
        opt = Optimizer(graph, self.vehicle_limits, plan, reference)
        query = DepartureQuery(
            "api",
            "syn-trip-api",
            q.original_route[0],
            q.original_route[-1],
            q.vehicle_type,
            q.original_departure_s,
            q.earliest_s,
            q.latest_s,
            q.as_of_s,
            q.preferred_arrival_s,
            1.8,
            q.mode,
            q.opted_in,
            consent,
            V2,
            sha,
            None,
            "PROVISIONAL",
        )
        try:
            response = opt.optimize(query, q.original_route)
        except (ValueError, KeyError) as exc:
            raise ServiceError("INVALID_DEPARTURE_QUERY", 422) from exc
        cleaned = {
            k: response.get(k)
            for k in (
                "status",
                "original_departure_s",
                "recommended_departure_s",
                "shift_s",
                "proposed_route",
                "schedule_penalty_s",
                "reason",
                "fallback",
            )
        }
        return cleaned | {
            "original_route": q.original_route,
            "source": "FROZEN_SIMULATED_REFERENCE",
            "data_class": "PROVISIONAL",
            "eta_interval_s": None,
            "forecast_available": False,
            "consent_applied": consent and q.opted_in,
            "quality_status": "RESEARCH_ESTIMATE",
        }

    def has_edge(self, network, edge_id):
        folder, sha = self.bundle(network)
        cache = self.__dict__.setdefault("_edge_ids", {})
        if sha not in cache:
            net = sumolib.net.readNet(str(folder / "network.net.xml"))
            cache[sha] = frozenset(edge.getID() for edge in net.getEdges())
        return edge_id in cache[sha]

    def geometry(self, network, sha, layer, coordinate_system):
        folder, _ = self.bundle(network)
        if network == FIXTURE and coordinate_system == "wgs84":
            raise ServiceError("SYNTHETIC_CRS_NO_WGS84", 422)
        net = sumolib.net.readNet(str(folder / "network.net.xml"))

        def xy(point):
            x, y = point[:2]
            return list(net.convertXY2LonLat(x, y)) if coordinate_system == "wgs84" else [x, y]

        names = osm_names(str(OSM_SOURCE)) if network == V2 else {}
        features = []
        if layer == "junctions":
            for node in net.getNodes():
                features.append(
                    {
                        "type": "Feature",
                        "id": node.getID(),
                        "properties": {},
                        "geometry": {"type": "Point", "coordinates": xy(node.getCoord())},
                    }
                )
        else:
            for edge in net.getEdges():
                if edge.getID().startswith(":"):
                    continue
                objects = edge.getLanes() if layer == "lanes" else (edge,)
                for item in objects:
                    shape = list(map(xy, item.getShape()))
                    if len(shape) >= 2:
                        features.append(
                            {
                                "type": "Feature",
                                "id": item.getID(),
                                # OSM street name when netconvert kept it ("" otherwise)
                                "properties": {
                                    "edge_id": edge.getID(),
                                    "name": edge.getName() or names.get(way_id(edge.getID()), ""),
                                },
                                "geometry": {"type": "LineString", "coordinates": shape},
                            }
                        )
        west, south, east, north = net.getBoundary()
        return {
            "type": "FeatureCollection"
            if coordinate_system == "wgs84"
            else "LocalFeatureCollection",
            "network_id": network,
            "network_sha256": sha,
            "coordinate_system": coordinate_system,
            "source": "REGISTERED_SUMO_GEOMETRY",
            "attribution": "© OpenStreetMap contributors" if network == V2 else None,
            "net_offset_m": list(net.getLocationOffset()),
            "bbox": [*xy((west, south)), *xy((east, north))],
            "features": features,
        }
