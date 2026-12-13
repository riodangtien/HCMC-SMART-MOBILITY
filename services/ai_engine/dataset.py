"""Versioned edge-minute dataset. Build features from closed intervals only."""

import argparse
import json
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from scripts.prepare_network import sha256
from scripts.run_smoke import ROOT, fingerprint, write_json

INTERVAL_S = 60
HORIZONS_S = (300, 900)
KEY = ["run_id", "edge_id", "end_s"]
SPLITS = ("train", "validation", "test")
SCHEMA_VERSION = 1
FEATURES = [
    "speed_mps",
    "density_veh_km",
    "entered_veh",
    "left_veh",
    "waiting_vehicle_s",
    "vehicle_count_mean",
    "speed_lag_1",
    "speed_lag_2",
    "speed_lag_3",
    "speed_roll_mean",
    "speed_roll_std",
    "speed_roll_count",
    "incoming_speed",
    "outgoing_speed",
    "spatial_speed",
    "incoming_sample_count",
    "outgoing_sample_count",
    "spatial_sample_count",
    "time_sin",
    "time_cos",
    "green_fraction",
    "congestion_indicator",
    "length_m",
    "speed_limit_mps",
    "lane_count",
    "in_degree",
    "out_degree",
    "direction_sin",
    "direction_cos",
    "demand_trips",
    "profile_offpeak",
    "profile_morning",
    "profile_afternoon",
    "profile_dense",
]
REQUIRED_RAW = {
    "edge_id",
    "begin_s",
    "end_s",
    "vehicle_seconds",
    "speed_mps",
    "density_veh_km",
    "entered_veh",
    "left_veh",
    "waiting_vehicle_s",
}


def graph_inputs(graph_dir: Path, bundle: Path) -> dict:
    nodes = pd.read_parquet(graph_dir / "graph-nodes.parquet")
    edges = pd.read_parquet(graph_dir / "graph-edges.parquet")
    adjacency = pd.read_parquet(graph_dir / "graph-adjacency.parquet")
    geography = gpd.read_file(bundle / "edges.geojson").to_crs(32648)
    nodes["node_id"] = nodes["node_id"].astype(str)
    edges = (
        edges.assign(edge_id=edges.edge_id.astype(str))
        .sort_values("edge_id")
        .reset_index(drop=True)
    )
    for key in ("edge_id", "next_edge_id"):
        adjacency[key] = adjacency[key].astype(str)
    if (
        not nodes.node_id.is_unique
        or not edges.edge_id.is_unique
        or adjacency.duplicated().any()
        or not geography.edge_id.is_unique
    ):
        raise ValueError("Graph keys must be unique.")
    identifiers = set(edges.edge_id)
    if identifiers != set(geography.edge_id) or not (
        set(adjacency.edge_id) | set(adjacency.next_edge_id)
    ).issubset(identifiers):
        raise ValueError("Graph and geography edge sets do not align.")
    connected_nodes = set(edges.from_node) | set(edges.to_node)
    if not connected_nodes.issubset(set(nodes.node_id)):
        raise ValueError("Graph edge endpoints missing from node table.")
    coordinates = nodes.set_index("node_id")[["x_m", "y_m"]]
    first = coordinates.loc[edges.from_node].to_numpy()
    second = coordinates.loc[edges.to_node].to_numpy()
    delta = second - first
    bearings = np.arctan2(delta[:, 1], delta[:, 0])
    edges["direction_sin"], edges["direction_cos"] = np.sin(bearings), np.cos(bearings)
    edges["edge_index"] = np.arange(len(edges), dtype=np.int32)
    edges["in_degree"] = edges.edge_id.map(adjacency.next_edge_id.value_counts()).fillna(0)
    edges["out_degree"] = edges.edge_id.map(adjacency.edge_id.value_counts()).fillna(0)
    geo = geography.set_index("edge_id").loc[edges.edge_id]
    edges["road_type"] = geo.highway_osm.fillna("unknown").to_numpy()
    edges["road_name"] = geo.name.fillna("").to_numpy()
    edges["lane_count"] = geo.lanes_sumo.to_numpy()
    edges["speed_limit_mps"] = geo.speed_sumo_mps.to_numpy()
    if (edges[["length_m", "lane_count", "speed_limit_mps"]] <= 0).any().any() or edges[
        list(("length_m", "lane_count", "speed_limit_mps"))
    ].isna().any().any():
        raise ValueError("Invalid graph lengths, lane counts, or speed limits.")
    midpoint = geo.geometry.interpolate(0.5, normalized=True)
    xy = np.c_[midpoint.x.to_numpy(), midpoint.y.to_numpy()]
    distances, indices = cKDTree(xy).query(xy, k=5, distance_upper_bound=120)
    pairs = []
    for edge_index, (dist, members) in enumerate(zip(distances, indices, strict=True)):
        for separation, neighbor_index in zip(dist, members, strict=True):
            if np.isfinite(separation) and edge_index != neighbor_index:
                pairs.append((edges.edge_id[neighbor_index], edges.edge_id[edge_index], separation))
    spatial = pd.DataFrame(pairs, columns=["source", "target", "distance_m"])
    signal_links = defaultdict(set)
    for connection in ET.parse(bundle / "network.net.xml").getroot().findall("connection"):
        if connection.get("tl") and connection.get("from") in identifiers:
            signal_links[connection.get("from")].add(
                (connection.attrib["tl"], int(connection.attrib["linkIndex"]))
            )
    graph_network = json.loads((bundle / "network-metadata.json").read_text(encoding="utf-8"))
    digest = sha256(bundle / "network.net.xml")
    if digest != graph_network["network_sha256"]:
        raise ValueError("Bundle network contents differ from metadata.")
    return {
        "edges": edges,
        "nodes": nodes,
        "adjacency": adjacency,
        "spatial": spatial,
        "signal_links": dict(signal_links),
        "network": graph_network,
        "hash": digest,
    }


def audit_frame(raw: pd.DataFrame, edges: set[str], stop_s: int) -> dict:
    if not REQUIRED_RAW.issubset(raw.columns):
        raise ValueError(f"Missing edge-series fields: {sorted(REQUIRED_RAW - set(raw.columns))}")
    if raw[["edge_id", "begin_s", "end_s"]].isna().any().any() or not set(
        raw.edge_id.astype(str)
    ).issubset(edges):
        raise ValueError("Raw keys are missing or outside the directed graph.")
    complete = (raw.end_s % INTERVAL_S == 0) & (raw.end_s - raw.begin_s == INTERVAL_S)
    bad_speed = raw.speed_mps.notna() & (
        ~np.isfinite(raw.speed_mps) | (raw.speed_mps < 0) | (raw.speed_mps > 45)
    )
    valid = raw.speed_mps.notna() & ~bad_speed & (raw.vehicle_seconds > 0)
    full_end = set(range(INTERVAL_S, int(stop_s) + 1, INTERVAL_S))
    return {
        "raw_rows": len(raw),
        "represented_edges": raw.edge_id.nunique(),
        "network_edges": len(edges),
        "unrepresented_edges": len(edges) - raw.edge_id.nunique(),
        "time_endpoints": raw.end_s.nunique(),
        "duplicate_edge_intervals": int(raw.duplicated(["edge_id", "end_s"]).sum()),
        "speed_null_rows": int(raw.speed_mps.isna().sum()),
        "speed_invalid_rows": int(bad_speed.sum()),
        "speed_zero_valid_rows": int((valid & (raw.speed_mps == 0)).sum()),
        "full_interval_rows": int(complete.sum()),
        "partial_rows": int((~complete).sum()),
        "partial_endpoints_s": sorted(int(t) for t in raw.loc[~complete, "end_s"].unique()),
        "missing_global_full_intervals_s": sorted(full_end - set(raw.loc[complete, "end_s"])),
        "expected_full_grid_rows": len(full_end) * len(edges),
        "valid_speed_full_rows": int((valid & complete).sum()),
        "absent_full_grid_rows": len(full_end) * len(edges) - int(complete.sum()),
    }


def align_signal(snapshots: Path, signals: dict) -> pd.DataFrame:
    rows = []
    for line in snapshots.read_text(encoding="utf-8").splitlines():
        snapshot = json.loads(line)
        end = snapshot["sim_time_s"]
        if end == 0 or end % INTERVAL_S:
            continue
        states = {
            entry["entity_id"]: entry["traffic_light_state"]
            for entry in snapshot["entities"]
            if entry["entity_type"] == "traffic_light"
        }
        for edge_id, links in signals.items():
            phases = []
            for light, index in sorted(links):
                state = states.get(light)
                if state is not None and index < len(state):
                    phases.append(state[index])
            if phases:
                rows.append(
                    (edge_id, end, "".join(phases), sum(p in "gG" for p in phases) / len(phases))
                )
    return pd.DataFrame(
        rows, columns=["edge_id", "end_s", "traffic_signal_state", "green_fraction"]
    )


def past_features(frame: pd.DataFrame) -> pd.DataFrame:
    """Exact lags; an absent edge-minute cannot shift later rows backward."""
    f = frame.copy()
    if f.duplicated(["edge_id", "end_s"]).any():
        raise ValueError("Duplicate edge-time features.")
    index = pd.MultiIndex.from_frame(f[["edge_id", "end_s"]])
    speed = pd.Series(f.speed_mps.to_numpy(dtype=float, na_value=np.nan), index=index)
    for offset in (1, 2, 3):
        shifted = pd.MultiIndex.from_arrays(
            [f.edge_id, f.end_s - offset * INTERVAL_S], names=index.names
        )
        f[f"speed_lag_{offset}"] = speed.reindex(shifted).to_numpy()
    lags = f[["speed_mps", "speed_lag_1", "speed_lag_2", "speed_lag_3"]]
    f["speed_roll_mean"] = lags.mean(axis=1)
    f["speed_roll_std"] = lags.std(axis=1, ddof=0)
    f["speed_roll_count"] = lags.count(axis=1)
    return f


def add_neighbors(frame: pd.DataFrame, pairs: pd.DataFrame, kind: str) -> pd.DataFrame:
    names = ["edge_id", "end_s", "speed_mps"]
    values = frame.loc[frame.speed_mps.notna(), names].rename(columns={"edge_id": "source"})
    matched = pairs[["source", "target"]].merge(values, on="source", how="inner")
    summary = (
        matched.groupby(["target", "end_s"], as_index=False)
        .agg(
            **{
                f"{kind}_speed": ("speed_mps", "mean"),
                f"{kind}_sample_count": ("speed_mps", "size"),
            }
        )
        .rename(columns={"target": "edge_id"})
    )
    result = frame.merge(summary, on=["edge_id", "end_s"], how="left", validate="one_to_one")
    result[f"{kind}_sample_count"] = result[f"{kind}_sample_count"].fillna(0).astype(np.int16)
    return result


def construct_features(raw: pd.DataFrame, run: Path, manifest: dict, graph: dict) -> pd.DataFrame:
    f = raw.loc[(raw.end_s - raw.begin_s == INTERVAL_S) & (raw.end_s % INTERVAL_S == 0)].copy()
    if f.duplicated(["edge_id", "end_s"]).any():
        raise ValueError("Duplicate edge minute; refusing to silently deduplicate.")
    f["end_s"] = f.end_s.astype(np.int32)
    f["begin_s"] = f.begin_s.astype(np.int32)
    f["time_interval_s"] = INTERVAL_S
    invalid = (
        ~np.isfinite(f.speed_mps)
        | (f.speed_mps < 0)
        | (f.speed_mps > 45)
        | (f.vehicle_seconds <= 0)
    )
    f["data_coverage"] = np.where(invalid, "source_speed_missing", "valid_speed")
    f.loc[invalid, "speed_mps"] = np.nan
    f["vehicle_count_mean"] = f.vehicle_seconds / INTERVAL_S
    f = past_features(f)
    adjacency = graph["adjacency"]
    incoming = adjacency.rename(columns={"edge_id": "source", "next_edge_id": "target"})
    outgoing = adjacency.rename(columns={"edge_id": "target", "next_edge_id": "source"})
    for pairs, kind in (
        (incoming, "incoming"),
        (outgoing, "outgoing"),
        (graph["spatial"], "spatial"),
    ):
        f = add_neighbors(f, pairs, kind)
    f = f.merge(graph["edges"], on="edge_id", how="left", validate="many_to_one")
    f = f.merge(
        align_signal(run / "snapshots.jsonl", graph["signal_links"]),
        on=["edge_id", "end_s"],
        how="left",
        validate="one_to_one",
    )
    # The hour is a declared simulated anchor, not an observed wall-clock timestamp.
    profile = manifest["demand"]["profile"]
    clock_start = {"morning": 7, "afternoon": 17, "offpeak": 12, "dense": 8}[profile] * 3600
    f["synthetic_time_of_day_s"] = (clock_start + f.end_s) % 86400
    angle = 2 * np.pi * f.synthetic_time_of_day_s / 86400
    f["time_sin"], f["time_cos"] = np.sin(angle), np.cos(angle)
    f["congestion_indicator"] = np.where(
        f.speed_mps.notna(), (f.speed_mps < 0.5 * f.speed_limit_mps).astype(float), np.nan
    )
    f["run_id"] = manifest["run_id"]
    f["network_version"] = graph["network"]["network_version"]
    f["network_sha256"] = graph["hash"]
    f["demand_profile"] = profile
    f["random_seed"] = manifest["seed"]
    f["demand_trips"] = manifest["demand"]["trips"]
    f["data_source"] = "simulated/SUMO; synthetic demand; OSM geometry"
    for mode in ("offpeak", "morning", "afternoon", "dense"):
        f[f"profile_{mode}"] = np.int8(mode == profile)
    return f.sort_values(["end_s", "edge_index"]).reset_index(drop=True)


def disjoint_runs(rows: list[dict]) -> dict:
    records = {}
    seeds = set()
    demand_hashes = set()
    for row in rows:
        run_id, split, seed, digest = (row[k] for k in ("run_id", "split", "seed", "demand_sha256"))
        if split not in SPLITS or run_id in records or seed in seeds or digest in demand_hashes:
            raise ValueError("Run, seed and demand must be unique across sealed split partitions.")
        records[run_id] = split
        seeds.add(seed)
        demand_hashes.add(digest)
    counts = {s: list(records.values()).count(s) for s in SPLITS}
    if not all(counts.values()):
        raise ValueError("All three dataset splits require accepted independent runs.")
    return counts


def aligned_target(frame: pd.DataFrame, horizon: int) -> pd.DataFrame:
    if horizon not in HORIZONS_S:
        raise ValueError("Only predeclared horizons are supported.")
    labels = frame[KEY + ["speed_mps"]].rename(columns={"speed_mps": "target_mps"})
    labels["end_s"] -= horizon
    aligned = frame.merge(labels, on=KEY, how="left", validate="one_to_one")
    aligned["horizon_s"] = horizon
    aligned["target_end_s"] = aligned.end_s + horizon
    aligned["eligible"] = aligned.speed_mps.notna() & aligned.target_mps.notna()
    return aligned


def build_dataset(bundle: Path, graph_dir: Path, run_root: Path, ledgers: list[Path], target: Path):
    graph = graph_inputs(graph_dir, bundle)
    ledger_rows = []
    plans = set()
    loaded = []
    for ledger in ledgers:
        data = json.loads(ledger.read_text(encoding="utf-8"))
        if data["network_sha256"] != graph["hash"]:
            raise ValueError("Batch ledger has a different graph hash.")
        plans.add(data["plan_sha256"])
        ledger_rows.extend(row for row in data["attempts"] if row["accepted"])
    if len(plans) != 1:
        raise ValueError("Batch ledgers must share a single registered plan.")
    target.mkdir(parents=True, exist_ok=False)
    for row in ledger_rows:
        run_id = row["run_id"]
        run = run_root / run_id
        manifest_path = run / "manifest.json"
        if sha256(manifest_path) != row["manifest_sha256"]:
            raise ValueError(f"Batch manifest hash changed: {run_id}")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if (
            manifest["status"] != "completed"
            or manifest["network_sha256"] != graph["hash"]
            or manifest["seed"] != row["actual_seed"]
            or manifest["scenario_id"] != "S0"
        ):
            raise ValueError(f"Batch manifest provenance inconsistent: {run_id}")
        edge_series = run / "edge-series.parquet"
        raw = pd.read_parquet(edge_series)
        audit = audit_frame(raw, set(graph["edges"].edge_id), manifest["steps"])
        f = construct_features(raw, run, manifest, graph)
        f["split"] = row["split"]
        loaded.append(
            (
                f,
                {
                    "run_id": run_id,
                    "split": row["split"],
                    "seed": manifest["seed"],
                    "profile": row["profile"],
                    "trips": row["trips"],
                    "steps": manifest["steps"],
                    "source_manifest_sha256": row["manifest_sha256"],
                    "demand_sha256": manifest["demand"]["demand_sha256"],
                    "edge_series_sha256": sha256(edge_series),
                    "snapshots_sha256": sha256(run / "snapshots.jsonl"),
                    "teleports": manifest["kpi"]["teleport_starts"],
                    "unfinished": manifest["kpi"]["unfinished_vehicles"],
                    "audit": audit,
                },
            )
        )
    rows = [meta for _, meta in loaded]
    splits = disjoint_runs(rows)
    panel = pd.concat([frame for frame, _ in loaded], ignore_index=True).sort_values(KEY)
    hashes = {
        row["run_id"]: fingerprint(
            {
                "edge": row["edge_series_sha256"],
                "snapshots": row["snapshots_sha256"],
                "split": row["split"],
                "manifest": row["source_manifest_sha256"],
            }
        )
        for row in rows
    }
    hashes.update({f"ledger_{i}": sha256(path) for i, path in enumerate(ledgers)})
    hashes.update(
        {
            "network": graph["hash"],
            "plan": next(iter(plans)),
            "feature_source": sha256(Path(__file__)),
            "adjacency": sha256(graph_dir / "graph-adjacency.parquet"),
            "graph_nodes": sha256(graph_dir / "graph-nodes.parquet"),
            "graph_edges": sha256(graph_dir / "graph-edges.parquet"),
            "edge_geography": sha256(bundle / "edges.geojson"),
        }
    )
    version = "traffic03ab-" + fingerprint(hashes)[:16]
    panel["dataset_version"] = version
    panel.to_parquet(target / "features.parquet", index=False, compression="zstd")
    edge_index = graph["edges"][
        [
            "edge_index",
            "edge_id",
            "from_node",
            "to_node",
            "direction_sin",
            "direction_cos",
            "length_m",
            "in_degree",
            "out_degree",
        ]
    ]
    edge_index.to_parquet(target / "edge-index.parquet", index=False, compression="zstd")
    index = graph["edges"].set_index("edge_id").edge_index
    adjacency = graph["adjacency"].assign(
        source_index=lambda d: d.edge_id.map(index),
        target_index=lambda d: d.next_edge_id.map(index),
    )
    adjacency.to_parquet(target / "directed-adjacency.parquet", index=False, compression="zstd")
    graph["spatial"].to_parquet(
        target / "spatial-neighbors.parquet", index=False, compression="zstd"
    )
    meta = {
        "dataset_version": version,
        "schema_version": SCHEMA_VERSION,
        "data_class": "simulated",
        "protocol": "held-out entire runs; exact-minute causal features; no shared temporal runs",
        "interval_s": INTERVAL_S,
        "horizons_s": list(HORIZONS_S),
        "network_sha256": graph["hash"],
        "feature_columns": FEATURES,
        "rows": rows,
        "source_ledgers": {path.name: sha256(path) for path in ledgers},
        "split_counts": splits,
        "panel_rows": len(panel),
        "graph_counts": {
            "nodes": len(graph["nodes"]),
            "edges": len(index),
            "directed_turns": len(adjacency),
            "spatial_pairs": len(graph["spatial"]),
        },
        "partial_rule": "discard partial source and label intervals; retain originals",
        "embargo_rule": "whole-run holdout; no shared timeline/windows between partitions; any "
        "future within-run boundary requires embargo >= horizon",
        "null_rule": "absent speed is unknown, never zero; target and persistence current speed "
        "must both be valid for the common comparison cohort",
        "file_sha256": {p.name: sha256(p) for p in target.glob("*.parquet")},
    }
    write_json(target / "dataset.json", meta)
    write_json(
        target / "split.json",
        {
            "version": version,
            "run_sets": {
                split: [
                    {"run_id": r["run_id"], "seed": r["seed"]} for r in rows if r["split"] == split
                ]
                for split in SPLITS
            },
            "embargo_if_within_run_s": list(HORIZONS_S),
        },
    )
    return meta


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--graph-dir", type=Path, required=True)
    parser.add_argument("--runs", type=Path, default=ROOT / "outputs")
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("ledgers", type=Path, nargs="+")
    args = parser.parse_args()
    meta = build_dataset(args.bundle, args.graph_dir, args.runs, args.ledgers, args.target)
    print(meta["dataset_version"], meta["panel_rows"], meta["split_counts"])


if __name__ == "__main__":
    main()
