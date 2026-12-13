"""Read-only GIS and Phase 03D retrospective, plus paired fixture summaries."""

import argparse
import json
import math
import re
from collections import Counter, defaultdict, deque
from itertools import product
from pathlib import Path
from xml.etree import ElementTree as ET

import pandas as pd
import sumolib
from scipy.stats import wasserstein_distance

from scripts.prepare_network import sha256
from scripts.run_smoke import ROOT, write_json
from services.signal_control.network import active, read_network

V2 = ROOT / "datasets/processed/van-thanh-v2"
OSM = ROOT / "datasets/raw/van-thanh.osm.xml"
STUDY = ROOT / "datasets/metadata/van-thanh-study.json"
D = ROOT / "outputs/phase03d-pilot"
EVAL = ROOT / "outputs/phase03d-evaluation-ready"


def rows(path):
    with path.open(encoding="utf-8") as file:
        yield from map(json.loads, file)


def csv(path, records):
    pd.DataFrame(records).to_csv(path, index=False)


def metres(a, b):
    x, y, xx, yy = map(math.radians, (*a, *b))
    value = math.sin((yy - y) / 2) ** 2 + math.cos(y) * math.cos(yy) * math.sin((xx - x) / 2) ** 2
    return 2 * 6371008.8 * math.asin(math.sqrt(min(1.0, value)))


def way_id(edge):
    candidate = re.match(r"-?(\d+)(?:$|[#.])", edge)
    return candidate.group(1) if candidate else None


def tls_paths(net, node, owners):
    """Bounded paths through permitted passenger turns; directions are kept separate."""
    output = {}
    for reverse in (False, True):
        queue = deque(
            (edge, [edge.getID()])
            for edge in (node.getIncoming() if reverse else node.getOutgoing())
            if edge.allows("passenger")
        )
        seen = set()
        while queue:
            edge, path = queue.popleft()
            if edge.getID() in seen:
                continue
            seen.add(edge.getID())
            endpoint = (edge.getFromNode() if reverse else edge.getToNode()).getID()
            for tls in owners.get(endpoint, []):
                output.setdefault((reverse, tls), path)
            next_edges = edge.getIncoming() if reverse else edge.getOutgoing()
            if len(path) < 5:
                for nxt, connections in next_edges.items():
                    if any(
                        c.getFromLane().allows("passenger") and c.getToLane().allows("passenger")
                        for c in connections
                    ):
                        queue.append((nxt, path + [nxt.getID()]))
    return [
        {
            "direction": "toward_focus" if rev else "away_from_focus",
            "tls": tls,
            "edges": list(reversed(path)) if rev else path,
        }
        for (rev, tls), path in sorted(output.items())
    ]


def network_audit(output):
    phase = read_network(V2 / "network.net.xml", V2 / "detectors.add.xml", STUDY)
    net = sumolib.net.readNet(str(V2 / "network.net.xml"))
    raw = ET.parse(OSM).getroot()
    nodes = {x.attrib["id"]: x for x in raw.findall("node")}
    ways = {x.attrib["id"]: x for x in raw.findall("way")}
    owners = defaultdict(list)
    inventory = []
    for site in phase["sites"]:
        reasons = set(site["excluded_reasons"])
        for j in site["junction_ids"]:
            owners[j].append(site["id"])
        blockers = {
            "junction_scope_unverified",
            "missing_foe_index",
            "protected_green_conflict",
            "pedestrian_conflicts_need_validation",
            "multiple_native_programs",
        }
        if not reasons:
            level = "ELIGIBLE"
        elif reasons & blockers:
            level = "BLOCKED"
        elif reasons <= {"incomplete_e2_lane_coverage"}:
            level = "PARTIALLY ELIGIBLE"
        else:
            level = "FIXED ONLY"
        inventory.append(
            {
                "id": site["id"],
                "classification": level,
                "program": site["program_id"],
                "type": site["program_type"],
                "offset_s": site["offset_s"],
                "junctions": "|".join(site["junction_ids"]),
                "links": len(site["links"]),
                "protected_states": sum(bool(active(p["state"])) for p in site["phases"]),
                "all_incoming_e2": site["all_incoming_lanes_have_e2"],
                "pedestrian_link_indices": "|".join(map(str, site["pedestrian_links"])),
                "unknown_link_indices": "|".join(map(str, site["unknown_links"])),
                "reasons": "|".join(sorted(reasons)),
                "field_confirmation": "MISSING",
            }
        )
    mapping = []
    for focus in phase["focus"]:
        node_id = focus["osm_node"]
        osm = nodes[node_id]
        lon, lat = float(osm.attrib["lon"]), float(osm.attrib["lat"])
        osm_ways = []
        for key, way in ways.items():
            if any(n.get("ref") == node_id for n in way.findall("nd")):
                tags = {t.get("k"): t.get("v") for t in way.findall("tag")}
                osm_ways.append(
                    {
                        "id": key,
                        **{
                            k: tags.get(k)
                            for k in ("name", "highway", "layer", "bridge", "tunnel", "oneway")
                        },
                    }
                )
        j = net.getNode(node_id)
        xy = net.convertXY2LonLat(*j.getCoord())
        edges = []
        for direction, items in (("in", j.getIncoming()), ("out", j.getOutgoing())):
            for edge in items:
                stem = way_id(edge.getID())
                edges.append(
                    {
                        "id": edge.getID(),
                        "way_stem": stem,
                        "known_osm_way": stem in ways,
                        "direction": direction,
                        "lanes": [lane.getID() for lane in edge.getLanes()],
                        "to": edge.getToNode().getID(),
                        "from": edge.getFromNode().getID(),
                    }
                )
        closest = min(
            (
                metres((lon, lat), net.convertXY2LonLat(*net.getNode(endpoint).getCoord())),
                endpoint,
                tls,
            )
            for endpoint, listed in owners.items()
            for tls in listed
        )
        moves = [
            {"tls": site["id"], "junction": m["junction_id"], "link": idx, **m}
            for site in phase["sites"]
            for idx, group in site["links"].items()
            for m in group
            if m["junction_id"] == node_id
        ]
        paths = tls_paths(net, j, owners)
        for path in paths:
            edge = path["edges"][-1] if path["direction"] == "away_from_focus" else path["edges"][0]
            path["matching_link_indices"] = sorted(
                {
                    idx
                    for site in phase["sites"]
                    if site["id"] == path["tls"]
                    for idx, group in site["links"].items()
                    for m in group
                    if m["from_edge" if path["direction"] == "away_from_focus" else "to_edge"]
                    == edge
                }
            )
        mapping.append(
            {
                **focus,
                "osm_lon": lon,
                "osm_lat": lat,
                "sumo_lon": xy[0],
                "sumo_lat": xy[1],
                "offset_m": metres((lon, lat), xy),
                "osm_ways": osm_ways,
                "sumo_edges": edges,
                "geometric_tls": closest[2],
                "geometric_tls_junction": closest[1],
                "geometric_distance_m": closest[0],
                "controlled_links": moves,
                "directed_paths": paths,
                "site_status": "PROVISIONAL",
            }
        )
    csv(output / "SIGNAL_CONTROLLER_INVENTORY.csv", inventory)
    csv(
        output / "JUNCTION_MAPPING.csv",
        [
            {
                k: json.dumps(v, ensure_ascii=False) if isinstance(v, list) else v
                for k, v in row.items()
            }
            for row in mapping
        ],
    )
    write_json(
        output / "gis-audit.json",
        {
            "source": "OSM snapshot and SUMO V2, no field/authority validation",
            "sources_sha256": {
                p.name: sha256(p)
                for p in (OSM, STUDY, V2 / "network.net.xml", V2 / "detectors.add.xml")
            },
            "classification": dict(Counter(x["classification"] for x in inventory)),
            "eligible": phase["eligible"],
            "controller_count": phase["controllers"],
            "mapping": mapping,
            "controllers": phase["sites"],
        },
    )


def retrospective(output):
    shift = []
    diagnostic = []
    intervention = []
    approaches = []
    for case, policy in product(
        ("smoke", "offpeak", "morning", "afternoon", "dense"),
        ("actuated", "pressure", "forecast-off", "forecast-on"),
    ):
        baseline = D / f"phase03d-{case}-fixed"
        other = D / f"phase03d-{case}-{policy}"
        metadata = json.loads((other / "manifest.json").read_text(encoding="utf-8"))
        for stream, keys, metrics in (
            (
                "edge-series",
                ["end_s", "edge_id"],
                ["speed_mps", "density_veh_km", "waiting_vehicle_s", "entered_veh"],
            ),
            ("queue-series", ["end_s", "lane_id"], ["queue_max_m", "halt_vehicle_s"]),
        ):
            a = pd.read_parquet(baseline / f"{stream}.parquet")
            b = pd.read_parquet(other / f"{stream}.parquet")
            combined = a.merge(
                b, on=keys, how="outer", suffixes=("_s0", "_s1"), validate="one_to_one"
            )
            for metric in metrics:
                x, y = combined[f"{metric}_s0"], combined[f"{metric}_s1"]
                paired = x.notna() & y.notna()
                shift.append(
                    {
                        "case": case,
                        "policy": policy,
                        "seed": metadata["seed"],
                        "stream": stream,
                        "metric": metric,
                        "union_cells": len(x),
                        "s0_observed": int(x.count()),
                        "s1_observed": int(y.count()),
                        "matched": int(paired.sum()),
                        "s0_median": x.median(),
                        "s1_median": y.median(),
                        "paired_median_delta": (y - x).median(),
                        "wasserstein_matched": wasserstein_distance(x[paired], y[paired])
                        if paired.any()
                        else None,
                    }
                )
            if case == "afternoon" and stream == "edge-series":
                totals = combined.groupby("edge_id")[
                    ["waiting_vehicle_s_s0", "waiting_vehicle_s_s1"]
                ].sum(min_count=1)
                totals["waiting_delta"] = (
                    totals["waiting_vehicle_s_s1"] - totals["waiting_vehicle_s_s0"]
                )
                totals = totals.dropna().sort_values("waiting_delta", ascending=False)
                for edge, row in totals.iterrows():
                    approaches.append({"policy": policy, "edge_id": edge, **row.to_dict()})
        if case == "afternoon":
            base = pd.read_parquet(baseline / "trips.parquet")
            new = pd.read_parquet(other / "trips.parquet")
            pair = base.merge(
                new, on=["vehicle_id", "vehicle_type", "schedule_s"], suffixes=("_s0", "_s1")
            )
            pair["departure_delta"] = pair["departure_s_s1"] - pair["departure_s_s0"]
            pair["in_network_delta"] = pair["duration_s_s1"] - pair["duration_s_s0"]
            pair["system_delta"] = (
                pair["system_time_lower_bound_s_s1"] - pair["system_time_lower_bound_s_s0"]
            )
            pair["departure_window"] = (pair["schedule_s"] // 600).astype(int) * 600
            for (bucket, vehicle), group in pair.groupby(["departure_window", "vehicle_type"]):
                diagnostic.append(
                    {
                        "policy": policy,
                        "departure_window_begin_s": bucket,
                        "vehicle_type": vehicle,
                        "n": len(group),
                        "both_completed": int(
                            (group["completed_s0"] & group["completed_s1"]).sum()
                        ),
                        "system_delta_mean_s": group["system_delta"].mean(),
                        "system_delta_p95_s": group["system_delta"].quantile(0.95),
                        "departure_delta_mean_s": group["departure_delta"].mean(),
                        "in_network_delta_mean_s": group["in_network_delta"].mean(),
                    }
                )
        if policy in ("pressure", "forecast-on"):
            decisions = list(rows(other / "decisions.jsonl"))
            for stage, count in Counter(
                (r["phase"], r["proposal"]["reason"], r["approval"]["reason"], r["execution"])
                for r in decisions
            ).items():
                intervention.append(
                    {
                        "case": case,
                        "policy": policy,
                        "phase": stage[0],
                        "proposal": stage[1],
                        "approval": stage[2],
                        "execution": stage[3],
                        "count": count,
                    }
                )
    csv(output / "historical-dataset-shift.csv", shift)
    csv(output / "historical-7104-trips.csv", diagnostic)
    csv(output / "historical-7104-edge-wait.csv", approaches)
    csv(output / "historical-decision-status.csv", intervention)
    coverage = pd.read_csv(EVAL / "forecast-shift.csv")
    historic_audit = json.loads((D / "signal-network-audit.json").read_text(encoding="utf-8"))
    site = next(site for site in historic_audit["sites"] if site["id"] == "2146838337")
    case_load = {"smoke": 100, "offpeak": 1000, "morning": 2500, "afternoon": 2500, "dense": 5000}
    load_map = pd.read_csv(EVAL / "run-kpis.csv").groupby("case")["trips"].first().to_dict()
    manifests = []
    for case, group in coverage.groupby("case"):
        run = D / f"phase03d-{case}-forecast-on"
        frames = {r["time_s"]: r["phase"] for r in rows(run / "signal-timeline.jsonl")}
        group = group.assign(
            phase=group["time_s"].map(frames),
            hour_bin_s=group["time_s"] // 600 * 600,
            load=load_map.get(case, case_load[case]),
        )
        for idx, items in site["links"].items():
            for m in items:
                data = group.loc[group["edge_id"] == m["to_edge"]]
                for key, table in data.groupby(["phase", "horizon_s", "hour_bin_s"], dropna=False):
                    manifests.append(
                        {
                            "case": case,
                            "scheduled": int(group["load"].iloc[0]),
                            "link": idx,
                            "from_lane": m["from_lane"],
                            "to_lane": m["to_lane"],
                            "target_edge": m["to_edge"],
                            "actual_phase": key[0],
                            "horizon_s": key[1],
                            "time_window_s": key[2],
                            "rows": len(table),
                            "prediction_present": int(table["prediction_speed_mps"].count()),
                            "target_present": int(table["target_speed_mps"].count()),
                            "historical_used_h5": int(table["used_h5"].eq(True).sum()),
                            "status_counts": json.dumps(
                                table["status"].fillna("UNKNOWN").value_counts().to_dict()
                            ),
                        }
                    )
    csv(output / "historical-forecast-movement.csv", manifests)
    write_json(
        output / "historical-inputs.json",
        {
            "evaluation_sha256": {
                name: sha256(EVAL / name)
                for name in (
                    "forecast-shift.csv",
                    "run-kpis.csv",
                    "forecast-intervention-check.json",
                )
            },
            "evidence_sha256": {
                p.relative_to(D).as_posix(): sha256(p)
                for p in sorted(D.glob("phase03d-*/*"))
                if p.name
                in (
                    "manifest.json",
                    "edge-series.parquet",
                    "queue-series.parquet",
                    "trips.parquet",
                    "closed-minutes.jsonl",
                    "decisions.jsonl",
                    "signal-timeline.jsonl",
                )
            },
            "intervention_check": json.loads(
                (EVAL / "forecast-intervention-check.json").read_text(encoding="utf-8")
            ),
        },
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("gis", "historical", "pilot"))
    parser.add_argument("output", type=Path)
    parser.add_argument("--work", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.command == "gis":
        network_audit(args.output)
    elif args.command == "historical":
        retrospective(args.output)
    else:
        from scripts.summarize_phase03e0 import pilot

        pilot(args.work, args.output)


if __name__ == "__main__":
    main()
