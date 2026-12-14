"""Preserve scheduled identities and use inherited routing, departure and CMS engines."""

from collections import Counter
from random import Random
from xml.etree import ElementTree as ET

from scripts.phase03f1_fixtures import alter
from scripts.run_smoke import ROOT
from services.cms.domain import Claim, Trip
from services.cms.engine import evaluate
from services.cms.policy import Registry
from services.departure.optimizer import DepartureQuery, Optimizer, Reference
from services.dpla.network import NETWORK, ROUTES, load_json, xml
from services.dpla.policy import PRIORITY
from services.routing.graph import RouteGraph
from services.simulation.demand import CLASS_BY_TYPE

VEHICLES = ROOT / "simulation/configs/vehicle-types.json"


def original(plan, seed, options):
    spec = plan["demand"]
    rng = Random(seed)
    multiplier = spec["load_multipliers"][options["load"]]
    slots = []
    for key, path in zip(
        ("east_trickle", "east_peak", "west", "cross_west", "cross_east"),
        (ROUTES[0], *ROUTES),
        strict=True,
    ):
        start, end, spacing = spec[key]
        interval = spacing / (multiplier if key != "east_trickle" else 1)
        for i in range(int((end - start) / interval)):
            slots.append((round(start + i * interval), key, path))
    cohort = []
    for index, (departure, key, route) in enumerate(sorted(slots)):
        lottery = rng.random()
        bus_rate = options.get("bus_rate", spec["priority_mix"]["bus"])
        urgent_rate = options.get("emergency_rate", spec["priority_mix"]["ambulance"])
        if key.startswith("east") and lottery < urgent_rate:
            mode = "ambulance"
        elif key.startswith("east") and lottery < urgent_rate + bus_rate:
            mode = "bus"
        else:
            mode = "motorcycle" if rng.random() < 0.55 else "car"
        occupancy = spec["occupancy"][mode]
        if mode == "bus":
            occupancy = options.get("bus_occupancy", occupancy)
        if mode == "car" and index % 9 == 0:
            occupancy = 3
        fixed = mode in ("bus", "ambulance") or rng.random() < 0.35 or departure < 310
        participates = rng.random() < options.get("participation", spec["participation"])
        compliant = rng.random() < options.get("compliance", spec["compliance"])
        if mode == "bus":
            participates = False
        cohort.append(
            {
                "id": f"syn-trip-{index:04}",
                "route": list(route),
                "original_departure_s": departure,
                "mode": mode,
                "occupancy": occupancy,
                "corridor_group": key,
                "fixed": fixed,
                "participates": participates,
                "compliant": compliant,
                "synthetic_emergency_duty": (mode == "ambulance" and index % 4 != 0),
            }
        )
    return cohort


def reference(graph, plan, types):
    opt = plan["optimizer"]
    start, finish = opt["synthetic_reference_peak_s"]
    bin_s = opt["reference_bin_s"]
    speeds = {}
    for t in range(0, plan["cutoff_s"] + bin_s, bin_s):
        slow = start <= t < finish
        speeds[str(t)] = {
            key: (
                opt["synthetic_main_peak_speed_mps"]
                if slow and key in ("approach_e", "main_e", "leave_e")
                else graph.speed[key]
            )
            for key in graph.edges
        }
    ref = Reference(
        graph.sha,
        "dpla-lab-preregistered-speed-profile-v1",
        bin_s,
        ("synthetic-exogenous-before-run",),
        speeds,
    )
    return Optimizer(graph, {k: v["maxSpeed"] for k, v in types.items()}, opt, ref), ref


def optimize(original_rows, graph, plan, types):
    planner, ref = reference(graph, plan, types)
    row_map = {}
    for row in original_rows:
        original_s = row["original_departure_s"]
        flex = 0 if row["fixed"] else 300
        path = row["route"]
        q = DepartureQuery(
            f"q-{row['id']}",
            row["id"],
            path[0],
            path[-1],
            row["mode"],
            original_s,
            max(0, original_s - flex),
            original_s + flex,
            0,
            None,
            3.3,
            "D3",
            row["participates"],
            row["participates"],
            graph.version,
            graph.sha,
            None,
            "SYNTHETIC",
        )
        decision = planner.optimize(q, path, route_locked=row["mode"] in ("bus", "ambulance"))
        applied = decision["status"] == "RECOMMEND" and row["compliant"]
        result = decision["recommended"] if applied else decision["baseline"]
        row_map[row["id"]] = {
            "trip_id": row["id"],
            "status": decision["status"],
            "reason": decision["reason"],
            "applied": applied,
            "route": result["route"],
            "departure_s": result["departure_s"],
            "recommended_route": decision["proposed_route"],
            "recommended_departure_s": decision["recommended_departure_s"],
            "reference_version": ref.version,
            "forecast_status": decision["forecast_availability"],
            "freeflow_s": sum(planner.core.freeflow(edge, row["mode"]) for edge in path),
            "best_estimated_benefit_s": decision["estimated_generalized_benefit_s"],
        }
    return row_map


def claims_for(row, plan, options):
    start = row["original_departure_s"]
    t = Trip(
        row["id"],
        "syn-scenario-dpla",
        row["mode"],
        row["mode"],
        row["occupancy"],
        start,
        ("syn-edge-from", "syn-edge-to"),
        "peak",
        ("OPTED_IN" if row["participates"] or row["mode"] == "ambulance" else "DECLINED"),
        row["response"],
        0,
        plan["cutoff_s"] + 1,
        options["cms_weights"],
    )
    values = {
        "mode": row["mode"],
        "occupancy": row["occupancy"],
        "accessibility": False,
        "urgency": "emergency_transport" if row["synthetic_emergency_duty"] else "routine",
        "response": row["response"],
        "emergency_duty": row["synthetic_emergency_duty"],
    }
    claims = [
        Claim(
            f"syn-claim-{row['id'][-4:]}-{key.replace('_', '-')}-a",
            t.trip_id,
            key,
            value,
            0,
            t.expires_s,
            issuer="mock-operator" if key in ("mode", "emergency_duty") else "mock-scenario",
        )
        for key, value in values.items()
    ]
    fault = options.get("fault")
    if fault == "missing_claims":
        claims = alter(claims, "mode", "missing", 1)
        claims = alter(claims, "emergency_duty", "missing", 1)
    if fault == "claim_conflict":
        claims = alter(claims, "mode", "conflicting", 1)
        claims = alter(claims, "emergency_duty", "conflicting", 1)
    if fault == "expired_claims":
        claims = alter(claims, "mode", "expired", 1)
        claims = alter(claims, "emergency_duty", "expired", 1)
    return t, claims


def synthetic_class(mode, tier):
    if tier in PRIORITY:
        return {"car": "hov", "bus": "bus", "ambulance": "emergency"}.get(mode, "motorcycle")
    return {"car": "passenger", "bus": "coach", "ambulance": "delivery"}.get(mode, "motorcycle")


def classify(original_rows, planned, plan, options):
    registry = Registry.load()
    results = {}
    manifest_rows = {}
    for row in original_rows:
        action = planned[row["id"]]
        response = (
            "accepted"
            if action["applied"]
            else "declined"
            if action["status"] == "RECOMMEND"
            else "fixed_schedule"
            if row["fixed"]
            else "no_offer"
        )
        t, claims = claims_for(row | {"response": response}, plan, options)
        result = evaluate(t, claims, registry, 1)
        tier = result["variant_levels"][options["cms_variant"]]
        required = synthetic_class(row["mode"], tier)
        results[row["id"]] = {
            "trip_scope": row["id"],
            "state": result["status"],
            "response": response,
            "tier": tier,
            "threshold": result["reference_threshold"],
            "context": result["context_level"],
            "p0": result["emergency_reference"],
            "claim_states": result["claim_states"],
            "reasons": result["explanation_codes"],
            "other_variants": result["variant_levels"],
            "computed_s": 1,
            "expires_s": result["expires_s"],
            "route_permissions_vclass": required,
        }
        manifest_rows[row["id"]] = row | {
            "response": response,
            "priority": tier,
            "vclass": required,
            "freeflow_s": action["freeflow_s"],
        }
    return manifest_rows, results


def route_file(path, trips, types, planned, apply_routing):
    root = ET.Element("routes")
    unique = sorted({(r["mode"], r["vclass"]) for r in trips.values()})
    for mode, channel in unique:
        props = {key: str(value) for key, value in types[mode].items()}
        ET.SubElement(
            root,
            "vType",
            props | {"id": f"{mode}-{channel}", "vClass": channel, "speedFactor": "1.0"},
        )
    transformed = []
    for row in trips.values():
        action = planned[row["id"]]
        route = action["route"] if apply_routing else row["route"]
        departure = action["departure_s"] if apply_routing else row["original_departure_s"]
        if (
            route[0] != row["route"][0]
            or route[-1] != row["route"][-1]
            or (row["fixed"] and departure != row["original_departure_s"])
            or (
                not row["participates"]
                and (route != row["route"] or departure != row["original_departure_s"])
            )
        ):
            raise ValueError("invalid_demand_transform")
        transformed.append((departure, row["id"], route, row))
    for departure, tid, route, row in sorted(transformed):
        vehicle = ET.SubElement(
            root,
            "vehicle",
            id=tid,
            type=f"{row['mode']}-{row['vclass']}",
            depart=str(departure),
            departLane="best",
            departSpeed="0",
        )
        ET.SubElement(vehicle, "route", edges=" ".join(route))
    xml(path, root)


def prepare(folder, network, plan, options, seed, setup):
    types = load_json(VEHICLES)["types"]
    graph = RouteGraph(network / "network.net.xml", network / "route-guards.json", NETWORK)
    base = original(plan, seed, options)
    planned = optimize(base, graph, plan, types)
    trips, cms = classify(base, planned, plan, options)
    for tid, trip in trips.items():
        nominal_class = CLASS_BY_TYPE[trip["mode"]]
        for path in (trip["route"], planned[tid]["route"]):
            if graph.validate(tuple(path), nominal_class):
                raise ValueError("invalid_route_movement")
            if any(not graph.edges[edge].allows(trip["vclass"]) for edge in path):
                raise ValueError("physical_class_route_mismatch")
    route_file(folder / "original.rou.xml", trips, types, planned, False)
    route_file(folder / "demand.rou.xml", trips, types, planned, "routing" in setup)
    counts = Counter(r["mode"] for r in trips.values())
    switches = {"route_changes": 0, "departure_changes": 0}
    if "routing" in setup:
        switches["route_changes"] = sum(t["route"] != planned[i]["route"] for i, t in trips.items())
        switches["departure_changes"] = sum(
            t["original_departure_s"] != planned[i]["departure_s"] for i, t in trips.items()
        )
    return trips, planned, cms, dict(counts), switches
