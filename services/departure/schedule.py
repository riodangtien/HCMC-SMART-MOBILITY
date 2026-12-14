"""Deterministic, lossless demand transformations and cohort selection."""

import hashlib
import json
from collections import Counter
from xml.etree import ElementTree as ET

from scripts.run_phase03e0 import xml
from services.departure.optimizer import DepartureQuery
from services.routing.traci_adapter import cohort
from services.simulation.demand import CLASS_BY_TYPE


def schedule(path):
    tree = ET.parse(path)
    root = tree.getroot()
    definitions = {r.attrib["id"]: tuple(r.attrib["edges"].split()) for r in root.findall("route")}
    vehicles = {v.attrib["id"]: v for v in root.findall("vehicle")}
    if len(vehicles) != len(root.findall("vehicle")):
        raise ValueError("duplicate_trip_id")
    return root, definitions, vehicles


def fixed_group(seed, vehicle_id, kind, plan):
    value = int.from_bytes(hashlib.sha256(f"{seed}:flex:{vehicle_id}".encode()).digest()[:4], "big")
    return 0 if kind == "bus" and plan["fixed_bus"] else plan["flexibility_minutes"][value % 4]


def peak(values, width):
    bins = Counter(int(t) // width * width for t in values)
    ordered = sorted(bins)
    global_peak = max(bins.values(), default=0)
    local = [
        {"bin_s": t, "count": bins[t]}
        for t in ordered
        if bins[t] > bins[t - width] and bins[t] >= bins[t + width]
    ]
    peaks = sorted(local, key=lambda b: (-b["count"], b["bin_s"]))
    return {
        "bins": dict(sorted(bins.items())),
        "peak": global_peak,
        "peak_window": peaks[0] if peaks else None,
        "secondary_peak": peaks[1] if len(peaks) > 1 else None,
    }


def identity(node):
    return node.tag, dict(node.attrib), (node.text or "").strip(), tuple(identity(e) for e in node)


def check(original, adjusted, graph, decisions, mode):
    a, ar, av = schedule(original)
    b, br, bv = schedule(adjusted)
    if set(av) != set(bv):
        raise ValueError("trip_cohort_changed")
    if [identity(e) for e in a.findall("vType")] != [identity(e) for e in b.findall("vType")]:
        raise ValueError("vehicle_type_definition_changed")
    for key in av:
        old, new = av[key], bv[key]
        old_route, new_route = ar[old.attrib["route"]], br[new.attrib["route"]]
        before = {k: v for k, v in old.attrib.items() if k not in ("route", "depart")}
        after = {k: v for k, v in new.attrib.items() if k not in ("route", "depart")}
        if before != after or [identity(e) for e in old] != [identity(e) for e in new]:
            raise ValueError("vehicle_attributes_or_stops_changed")
        if new_route[0] != old_route[0] or new_route[-1] != old_route[-1]:
            raise ValueError("od_changed")
        if graph.validate(new_route, CLASS_BY_TYPE[old.attrib["type"]]):
            raise ValueError("illegal_applied_route")
        d = decisions[key]
        t = float(new.attrib["depart"])
        if t != d["applied_departure_s"] or list(new_route) != d["applied_route"]:
            raise ValueError("decision_demand_mismatch")
        if not d["earliest_s"] <= t <= d["latest_s"] or (
            d["flex_minutes"] == 0 and t != d["original_s"]
        ):
            raise ValueError("schedule_window_violated")
        if (mode in ("D0", "D1") and t != d["original_s"]) or (
            mode in ("D0", "D2") and new_route != old_route
        ):
            raise ValueError("ablation_policy_violated")
        if d["status"] != "accepted" and (t != d["original_s"] or new_route != old_route):
            raise ValueError("nonconsenting_or_unoffered_demand_changed")
    return {
        "trips": len(av),
        "identity_checked": True,
        "OD_checked": True,
        "vehicle_attributes_checked": True,
        "flexible_windows_checked": True,
        "mode": mode,
    }


def adapt(original, adjusted, journal, optimizer, plan, mode, p, c, seed, *, flex_override=None):
    root, definitions, vehicles = schedule(original)
    width = plan["reference"]["bin_s"]
    bins = Counter(int(float(v.attrib["depart"])) // width for v in vehicles.values())
    capacity = dict(bins)
    initial_peak = max(bins.values())
    slot_cap = max(1, int(initial_peak * plan["slot_cap"]["relative_peak"]))
    decisions = {}
    import time

    network = optimizer.graph
    for key, v in sorted(
        vehicles.items(), key=lambda item: (float(item[1].attrib["depart"]), item[0])
    ):
        t = float(v.attrib["depart"])
        path = definitions[v.attrib["route"]]
        kind = v.attrib["type"]
        flex = (
            fixed_group(seed, key, kind, plan)
            if flex_override is None or kind == "bus"
            else flex_override
        )
        p_yes, c_yes = cohort(seed, key, p, c)
        free = sum(optimizer.core.freeflow(e, kind) for e in path)
        # A known desired-arrival value is synthetic, determined before routing.
        desired = (
            round(t + free + 60, 2)
            if int.from_bytes(hashlib.sha256(key.encode()).digest()[:2], "big") % 2
            else None
        )
        q = DepartureQuery(
            "q-" + key,
            key,
            path[0],
            path[-1],
            kind,
            t,
            round(max(0, t - flex * 60), 2),
            round(t + 60 * flex, 2),
            0.0,
            desired,
            1.8,
            mode,
            p_yes,
            p_yes,
            network.version,
            network.sha,
            optimizer.forecast.model_version if optimizer.forecast else None,
            "PROVISIONAL" if network.version == "van-thanh-v2" else "SYNTHETIC",
        )
        before = time.perf_counter()

        def available(candidate, source=int(t) // width):
            target = int(candidate) // width
            ceiling = max(capacity.get(target, 0), slot_cap)
            return target == source or bins[target] < ceiling

        result = optimizer.optimize(q, path, available, route_locked=v.find("stop") is not None)
        latency = (time.perf_counter() - before) * 1000
        offered = result["status"] == "RECOMMEND"
        accepted = offered and c_yes
        status = (
            "accepted"
            if accepted
            else "declined"
            if offered
            else "no_offer"
            if p_yes
            else "nonparticipant"
        )
        applied = result["recommended"] if accepted else result["baseline"]
        apply_t = applied["departure_s"]
        apply_path = tuple(applied["route"])
        if apply_t != t:
            bins[int(t) // width] -= 1
            bins[int(apply_t) // width] += 1
            v.attrib["depart"] = f"{apply_t:.2f}"
        if apply_path != path:
            label = "e2-route-" + hashlib.sha256("|".join(apply_path).encode()).hexdigest()[:24]
            if label not in definitions:
                node = ET.Element("route", id=label, edges=" ".join(apply_path))
                root.insert(0, node)
                definitions[label] = apply_path
            elif definitions[label] != apply_path:
                raise ValueError("route_id_collision")
            v.attrib["route"] = label
        decisions[key] = {
            "trip_id": key,
            "kind": kind,
            "origin": path[0],
            "destination": path[-1],
            "original_s": t,
            "original_route": list(path),
            "earliest_s": q.earliest_s,
            "latest_s": q.latest_s,
            "flex_minutes": flex,
            "preferred_arrival_s": desired,
            "participant": p_yes,
            "compliance_draw": c_yes,
            "offered": offered,
            "status": status,
            "applied_departure_s": apply_t,
            "applied_route": list(apply_path),
            "pretrip_eta_s": applied["arrival_s"],
            "fallback_edges": applied["freeflow_edges"],
            "edge_opportunities": len(apply_path),
            "forecast_edges": applied["forecast_edges"],
            "forecast_availability": applied["forecast_availability"],
            "candidate_count": len(result["candidates"]),
            "freeflow_original_s": free,
            "estimated_travel_benefit_s": result["estimated_travel_benefit_s"],
            "estimated_generalized_benefit_s": result["estimated_generalized_benefit_s"],
            "reason": result["reason"],
            "optimization_ms": latency,
            "query": result["query"],
            "proposed": result["recommended"],
            "baseline": result["baseline"],
            "alternatives": result["candidates"],
        }
    for v in vehicles.values():
        root.remove(v)
    root.extend(
        sorted(vehicles.values(), key=lambda v: (float(v.attrib["depart"]), v.attrib["id"]))
    )
    xml(adjusted, root)
    with journal.open("x", encoding="utf-8", newline="\n") as file:
        for entry in decisions.values():
            file.write(json.dumps(entry, allow_nan=False, sort_keys=True) + "\n")
    return decisions
