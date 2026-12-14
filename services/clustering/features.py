"""Allowlisted feature contracts, traffic aggregation and directional chain registry."""

import hashlib
import math
from collections import defaultdict
from itertools import pairwise
from xml.etree import ElementTree as ET

import numpy as np
import pandas as pd
import sumolib

from services.simulation.demand import source_way

META = ("sample_id", "entity_id", "run_id", "seed", "split", "network_version", "quality")
A_SPEC = {
    "numeric": ("route_distance_m", "flex_minutes", "in_planned_peak"),
    "cyclic": ("departure_sin", "departure_cos"),
    "categories": ("vehicle_mode",),
}
ROAD_MODES = {"motorcycle", "car", "bus", "ambulance"}


def circle(seconds):
    if not math.isfinite(seconds) or not 0 <= seconds < 86400:
        raise ValueError("invalid_simulation_clock")
    rad = seconds * 2 * math.pi / 86400
    return math.sin(rad), math.cos(rad)


def feature_spec(model, bins, variant="shape"):
    if model == "A":
        return A_SPEC
    if model == "B":
        return {
            "numeric": tuple(f"flow_rate_{i}" for i in range(bins))
            + tuple(f"speed_{i}_mps" for i in range(bins))
            + ("log_wait_total_s", "peak_flow_ratio"),
            "cyclic": (),
            "categories": (),
        }
    if model == "C" and variant == "shape":
        return {
            "numeric": tuple(f"share_{i}" for i in range(bins))
            + ("peak_width_bins", "offpeak_share", "mean_speed_mps"),
            "cyclic": (),
            "categories": (),
        }
    if model == "C" and variant == "magnitude":
        return {
            "numeric": tuple(f"flow_rate_{i}" for i in range(bins))
            + ("peak_width_bins", "offpeak_flow_veh_h", "mean_speed_mps"),
            "cyclic": (),
            "categories": (),
        }
    raise ValueError("unknown_feature_set")


def validate_columns(frame, spec):
    expected = set(META).union(*map(set, spec.values()))
    if set(frame) != expected:
        raise ValueError("private_or_unregistered_columns")
    if frame["sample_id"].duplicated().any() or frame["sample_id"].isna().any():
        raise ValueError("duplicate_or_missing_sample_id")
    ledger = frame[["run_id", "seed", "split"]].drop_duplicates()
    if ledger["run_id"].duplicated().any() or ledger.groupby("seed")["split"].nunique().max() > 1:
        raise ValueError("run_or_seed_leakage")
    if frame["network_version"].nunique() != 1 or frame["quality"].nunique() != 1:
        raise ValueError("mixed_network_or_class")
    if not set(frame["split"]) <= {"train", "validation", "evaluation"}:
        raise ValueError("unknown_data_split")
    if not set(frame["quality"]) <= {"SIMULATED_ON_SYNTHETIC", "SIMULATED_PROVISIONAL"}:
        raise ValueError("prohibited_data_class")


def behavior(records, manifest, split, lengths, window):
    rows = []
    seen = set()
    for item in records:
        trip = item["trip_id"]
        mode = item["kind"]
        path = item["original_route"]
        t = float(item["original_s"])
        flex = float(item["flex_minutes"])
        if trip in seen or mode not in ROAD_MODES or not path or flex not in (0, 10, 15, 30):
            raise ValueError("invalid_or_duplicate_trip")
        seen.add(trip)
        sine, cosine = circle(t)
        size = sum(lengths[e] for e in path)
        if not math.isfinite(size) or size <= 0:
            raise ValueError("invalid_original_distance")
        sample = hashlib.sha256(f"E3-A:{manifest['run_id']}:{trip}".encode()).hexdigest()[:22]
        rows.append(
            {
                "sample_id": sample,
                "entity_id": sample,
                "run_id": manifest["run_id"],
                "seed": manifest["seed"],
                "split": split,
                "network_version": manifest["network_version"],
                "quality": "SIMULATED_ON_SYNTHETIC",
                "vehicle_mode": mode,
                "route_distance_m": size,
                "flex_minutes": flex,
                "in_planned_peak": float(
                    window["simulated_peak_start_s"] <= t < window["simulated_peak_end_s"]
                ),
                "departure_sin": sine,
                "departure_cos": cosine,
            }
        )
    return pd.DataFrame(rows)


def make_network(path):
    return sumolib.net.readNet(str(path))


def junction_registry(net, audit):
    result = []
    for site in audit["sites"]:
        if len(site["junction_ids"]) != 1:
            continue
        node = net.getNode(site["junction_ids"][0])
        edges = sorted(
            e.getID() for e in node.getIncoming() if e.allows("passenger") or e.allows("motorcycle")
        )
        if edges:
            x, y = node.getCoord()
            result.append(
                {
                    "entity_id": str(node.getID()),
                    "tls_id": site["id"],
                    "edges": edges,
                    "x_m": x,
                    "y_m": y,
                    "incoming_detector_complete": site["all_incoming_lanes_have_e2"],
                    "capacity_veh_h": None,
                    "data_quality": "PROVISIONAL_SIMULATED_V2",
                    "scope": "SUMO single-junction TLS proxy, no authority confirmation",
                }
            )
    if len({x["entity_id"] for x in result}) != len(result):
        raise ValueError("multiple_signal_ids_for_one_junction")
    return sorted(result, key=lambda item: item["entity_id"])


def raw_ways(path):
    result = {}
    for _, element in ET.iterparse(path, events=("end",)):
        if element.tag == "way":
            tags = {x.attrib["k"]: x.attrib["v"] for x in element.findall("tag")}
            if "highway" in tags:
                result[element.attrib["id"]] = tags
            element.clear()
        elif element.tag in ("node", "relation"):
            element.clear()
    return result


def chains(members, outgoing):
    """Split at branch/merge points and discard loops; never join on proximity."""
    incoming = defaultdict(list)
    for edge in members:
        for target in outgoing[edge]:
            incoming[target].append(edge)
    used = set()
    for edge in sorted(members):
        prev = incoming[edge]
        if len(prev) == 1 and len(outgoing[prev[0]]) == 1:
            continue
        path = []
        current = edge
        while current not in used:
            path.append(current)
            used.add(current)
            candidates = outgoing[current]
            if len(candidates) != 1 or len(incoming[candidates[0]]) != 1:
                break
            current = candidates[0]
        if path:
            yield path


def corridor_registry(net, way_tags, minimum, max_gap, min_ratio):
    classes = defaultdict(dict)
    for edge in net.getEdges():
        if not (edge.allows("passenger") or edge.allows("motorcycle")):
            continue
        tags = way_tags.get(source_way(edge))
        if not tags or not tags.get("name"):
            continue
        bridge, tunnel = tags.get("bridge", "no"), tags.get("tunnel", "no")
        grade = tags.get("layer", "0" if bridge == tunnel == "no" else "unknown")
        # Unresolved bridge/tunnel level is excluded rather than merged by name.
        if grade == "unknown":
            continue
        classes[tags["name"], grade, bridge, tunnel][edge.getID()] = edge
    rows = []
    for (name, grade, bridge, tunnel), members in sorted(classes.items()):
        adjacent = {}
        for key, edge in members.items():
            options = {
                target.getID()
                for cls in ("passenger", "motorcycle")
                for target in edge.getAllowedOutgoing(cls)
                if target.getID() in members and target.getToNode() != edge.getFromNode()
            }
            adjacent[key] = sorted(options)
        for path in chains(members, adjacent):
            length = sum(members[k].getLength() for k in path)
            if length < minimum:
                continue
            start = members[path[0]].getFromNode().getCoord()
            end = members[path[-1]].getToNode().getCoord()
            if math.dist(start, end) < minimum / 2:
                continue
            bearing = (math.degrees(math.atan2(end[0] - start[0], end[1] - start[1])) + 360) % 360
            shape = []
            for key in path:
                for point in members[key].getShape():
                    if not shape or point != shape[-1]:
                        shape.append(point)
            identifier = hashlib.sha256("|".join(path).encode()).hexdigest()[:16]
            rows.append(
                {
                    "entity_id": "corridor-" + identifier,
                    "name": name,
                    "edges": path,
                    "entry_edge": path[0],
                    "connection_valid": all(b in adjacent[a] for a, b in pairwise(path)),
                    "layer": grade,
                    "bridge": bridge,
                    "tunnel": tunnel,
                    "length_m": length,
                    "lane_counts": [members[k].getLaneNumber() for k in path],
                    "bearing_deg": bearing,
                    "start_xy": start,
                    "end_xy": end,
                    "shape_xy": shape,
                    "source": "OSM named way tags and class-legal SUMO V2 directed turns",
                    "mapping_confidence": "PROVISIONAL_NETWORK_TOPOLOGY",
                    "reverse_entity_id": None,
                }
            )
    rows.sort(key=lambda item: item["entity_id"])
    # Link only unique mutual opposite-direction matches with same grade and similar length.
    lookup = defaultdict(list)
    for a in rows:
        for b in rows:
            if a is b or any(a[k] != b[k] for k in ("name", "layer", "bridge", "tunnel")):
                continue
            ratio = min(a["length_m"], b["length_m"]) / max(a["length_m"], b["length_m"])
            if (
                ratio >= min_ratio
                and max(
                    math.dist(a["start_xy"], b["end_xy"]), math.dist(a["end_xy"], b["start_xy"])
                )
                <= max_gap
            ):
                angle = abs(((a["bearing_deg"] - b["bearing_deg"] + 180) % 360) - 180)
                if angle >= 150:
                    lookup[a["entity_id"]].append(b["entity_id"])
    for a in rows:
        peers = lookup[a["entity_id"]]
        if len(peers) == 1 and lookup[peers[0]] == [a["entity_id"]]:
            a["reverse_entity_id"] = peers[0]
    return rows


def measure_panel(edges, rows, manifest, split, window, model):
    begin, end, step = (window[k] for k in ("begin_s", "end_s", "bin_s"))
    if manifest["steps"] < end or end <= begin or (end - begin) % step or step % 60:
        raise ValueError("insufficient_or_partial_time_coverage")
    fields = [
        "begin_s",
        "end_s",
        "edge_id",
        "left_veh",
        "entered_veh",
        "vehicle_seconds",
        "speed_mps",
        "waiting_vehicle_s",
    ]
    if not set(fields) <= set(edges):
        raise ValueError("missing_edge_profile_columns")
    table = edges.loc[edges["begin_s"].ge(begin) & edges["end_s"].le(end), fields].copy()
    if (table["end_s"] - table["begin_s"]).ne(60).any() or table.duplicated(
        ["begin_s", "edge_id"]
    ).any():
        raise ValueError("partial_or_duplicate_profile_cell")
    table["bin_s"] = ((table["begin_s"] - begin) // step * step + begin).astype(int)
    table["speed_exposure"] = table["vehicle_seconds"].where(table["speed_mps"].notna(), 0)
    table["speed_times_exposure"] = table["speed_mps"].fillna(0) * table["speed_exposure"]
    sums = table.groupby(["edge_id", "bin_s"])[
        ["left_veh", "entered_veh", "waiting_vehicle_s", "speed_exposure", "speed_times_exposure"]
    ].sum()
    by_edge = {e: part.droplevel(0) for e, part in sums.groupby(level=0)}
    empty = pd.DataFrame(columns=sums.columns)
    records = []
    for item in rows:
        index = range(begin, end, step)
        pieces = {
            e: by_edge.get(e, empty).reindex(index, fill_value=0).astype(float)
            for e in item["edges"]
        }
        aggregate = sum(pieces.values())
        flow = aggregate["left_veh"] if model == "B" else pieces[item["entry_edge"]]["entered_veh"]
        for t, row in aggregate.iterrows():
            exp = row["speed_exposure"]
            value = flow.loc[t]
            records.append(
                {
                    "entity_id": item["entity_id"],
                    "run_id": manifest["run_id"],
                    "seed": manifest["seed"],
                    "split": split,
                    "network_version": manifest["network_version"],
                    "quality": "SIMULATED_PROVISIONAL",
                    "bin_s": int(t),
                    "flow_count": float(value),
                    "flow_veh_h": float(value) * 3600 / step,
                    "speed_mps": float(row["speed_times_exposure"] / exp) if exp else None,
                    "speed_exposure_s": float(exp),
                    "waiting_vehicle_s": float(row["waiting_vehicle_s"]),
                    "capacity_veh_h": None,
                    "v_by_c": None,
                }
            )
    return pd.DataFrame(records)


def profile_features(panel, model, bins):
    records = []
    for (entity, run), group in panel.groupby(["entity_id", "run_id"], sort=True):
        part = group.sort_values("bin_s")
        if len(part) != bins:
            raise ValueError("incomplete_profile_window")
        flow = part["flow_veh_h"].to_numpy()
        speed = part["speed_mps"].to_numpy(dtype=float)
        row = {k: part[k].iloc[0] for k in ("seed", "split", "network_version", "quality")}
        row.update({"sample_id": f"{run}/{entity}", "entity_id": entity, "run_id": run})
        valid = part["speed_exposure_s"].gt(0).sum()
        avg_speed = part["speed_mps"].mean()
        if model == "B":
            row.update({f"flow_rate_{i}": float(v) for i, v in enumerate(flow)})
            row.update({f"speed_{i}_mps": float(v) for i, v in enumerate(speed)})
            row.update(
                {
                    "log_wait_total_s": math.log1p(part["waiting_vehicle_s"].sum()),
                    "peak_flow_ratio": float(flow.max() / flow.mean()) if flow.mean() else 0.0,
                }
            )
        else:
            total = flow.sum()
            shares = flow / total if total else np.zeros(bins)
            row.update({f"share_{i}": float(v) for i, v in enumerate(shares)})
            row.update({f"flow_rate_{i}": float(v) for i, v in enumerate(flow)})
            row.update(
                {
                    "offpeak_share": float((shares[0] + shares[-1]) / 2),
                    "offpeak_flow_veh_h": float((flow[0] + flow[-1]) / 2),
                    "peak_width_bins": int((flow >= 0.60 * flow.max()).sum()) if total else 0,
                    "mean_speed_mps": avg_speed,
                }
            )
        row["covered_bins"] = int(valid)
        records.append(row)
    return pd.DataFrame(records)


def retain_covered(frame, min_bins):
    """Choose entities by training exposure; validation/evaluation cannot admit an entity."""
    train = frame.loc[frame["split"].eq("train")]
    keep = train.groupby("entity_id")["covered_bins"].median().ge(min_bins)
    allowed = keep.index[keep]
    return frame.loc[frame["entity_id"].isin(allowed)].copy(), keep.rename("train_eligible")
