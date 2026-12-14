"""Derive three distinct datasets from verified historical simulation runs."""

import argparse
import json
import time
from pathlib import Path
from xml.etree import ElementTree as ET

import pandas as pd

from scripts.prepare_network import sha256
from scripts.run_phase03e2 import FIXTURE, V2, lines, load, verify
from scripts.run_signal_experiment import BUNDLE, FOCUS
from scripts.run_smoke import ROOT, write_json
from services.clustering.features import (
    behavior,
    corridor_registry,
    feature_spec,
    junction_registry,
    make_network,
    measure_panel,
    profile_features,
    raw_ways,
    retain_covered,
)
from services.signal_control.network import read_network

PLAN = ROOT / "simulation/configs/phase03e3-clustering-plan.json"


def load_run(root, network, stage, seed, protocol):
    path = root / stage / network / f"{network}-{stage}-{seed}-D0"
    m = load(path / "manifest.json")
    if verify(path)["run_status"] != "completed":
        raise ValueError("source_run_not_complete")
    expected = protocol["fixture_sha256" if network == FIXTURE else "v2_sha256"]
    if m["network_sha256"] != expected or (m["seed"], m["stage"], m["arm"], m["signal_policy"]) != (
        seed,
        stage,
        "D0",
        "native-fixed",
    ):
        raise ValueError("source_run_lineage_mismatch")
    return path, m


def source_record(path, manifest, root, names, schema):
    return {
        "run_id": manifest["run_id"],
        "seed": manifest["seed"],
        "source_phase": "03E.2",
        "source_stage": manifest["stage"],
        "network_version": manifest["network_version"],
        "network_sha256": manifest["network_sha256"],
        "data_class": "SIMULATED",
        "input_demand_class": "SYNTHETIC",
        "geography_quality": manifest["data_quality"],
        "coverage": {
            "simulation_start_s": 0,
            "simulation_stop_s": manifest["steps"],
            "scheduled": manifest["load"],
        },
        "locators": {n: (path / n).relative_to(root).as_posix() for n in names},
        "files_sha256": {n: sha256(path / n) for n in names},
        "schema": schema,
        "missingness_method": "See per-feature null counts; absence of vehicle speed is missing.",
    }


def ensure_windows(run, window):
    """EdgeData excludes empty cells, but the enclosing minute must actually exist."""
    root = ET.parse(run / "edge-metrics.xml").getroot()
    bounds = {
        (int(float(i.get("begin"))), int(float(i.get("end")))) for i in root.findall("interval")
    }
    need = {(t, t + 60) for t in range(window["begin_s"], window["end_s"], 60)}
    if not need <= bounds:
        raise ValueError("missing_complete_edgedata_intervals")


def enrich_profiles(panel, registry, out, name):
    if name != "C":
        return
    direction = {x["entity_id"]: x["reverse_entity_id"] for x in registry}
    x = panel.assign(reverse_entity_id=panel["entity_id"].map(direction))
    partner = panel.loc[:, ["run_id", "bin_s", "entity_id", "flow_count"]].rename(
        columns={"entity_id": "reverse_entity_id", "flow_count": "reverse_flow_count"}
    )
    x = x.merge(
        partner, on=["run_id", "bin_s", "reverse_entity_id"], how="left", validate="many_to_one"
    )
    denom = x["flow_count"] + x["reverse_flow_count"]
    x["directional_imbalance"] = (x["flow_count"] - x["reverse_flow_count"]).div(
        denom.where(denom.gt(0))
    )
    x.to_csv(out / "C-directional-imbalance.csv", index=False)


def build(source, out):
    protocol = load(PLAN)
    out.mkdir(parents=True)
    started = time.perf_counter()
    window = protocol["window"]
    fixture_net = source / "fixture/network.net.xml"
    network = BUNDLE / "network.net.xml"
    raw = ROOT / "datasets/raw/van-thanh.osm.xml"
    if (
        sha256(fixture_net) != protocol["fixture_sha256"]
        or sha256(network) != protocol["v2_sha256"]
    ):
        raise ValueError("geometry_hash_mismatch")
    net = make_network(network)
    audit = read_network(network, BUNDLE / "detectors.add.xml", FOCUS)
    reg_b = junction_registry(net, audit)
    cor = protocol["corridor"]
    reg_c = corridor_registry(
        net,
        raw_ways(raw),
        cor["min_length_m"],
        cor["reversed_endpoint_max_m"],
        cor["min_length_ratio"],
    )
    write_json(out / "B-junction-registry.json", reg_b)
    write_json(out / "C-corridor-registry.json", reg_c)
    for name, data in (("B", reg_b), ("C", reg_c)):
        simple = []
        for row in data:
            simple.append(
                {
                    k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, tuple)) else v)
                    for k, v in row.items()
                    if k != "shape_xy"
                }
            )
        pd.DataFrame(simple).to_csv(out / f"{name}-registry.csv", index=False)
    fixture = make_network(fixture_net)
    lengths = {e.getID(): float(e.getLength()) for e in fixture.getEdges()}
    assembled = {name: [] for name in ("A", "B", "C")}
    sources = {name: [] for name in ("A", "B", "C")}
    queues = []
    for split, group in protocol["splits"].items():
        for seed in group["seeds"]:
            stage = group["stage"]
            run, m = load_run(source, FIXTURE, stage, seed, protocol)
            frame = behavior(lines(run / "schedule-decisions.jsonl"), m, split, lengths, window)
            assembled["A"].append(frame)
            sources["A"].append(
                source_record(
                    run,
                    m,
                    source,
                    ["manifest.json", "original.rou.xml", "schedule-decisions.jsonl"],
                    "original route, schedule, vehicle mode and synthetic allowed flexibility",
                )
            )
            run, m = load_run(source, V2, stage, seed, protocol)
            edges = pd.read_csv(run / "edges.csv", dtype={"edge_id": "str"})
            ensure_windows(run, window)
            for name, registry in (("B", reg_b), ("C", reg_c)):
                assembled[name].append(measure_panel(edges, registry, m, split, window, name))
                sources[name].append(
                    source_record(
                        run,
                        m,
                        source,
                        ["manifest.json", "edge-metrics.xml", "edges.csv", "queues.jsonl"],
                        "60s SUMO road edge measures with logged complete intervals",
                    )
                )
            all_incoming = {e: item["entity_id"] for item in reg_b for e in item["edges"]}
            sizes = {item["entity_id"]: len(item["edges"]) for item in reg_b}
            for q in lines(run / "queues.jsonl"):
                if not window["begin_s"] <= q["time_s"] < window["end_s"]:
                    continue
                by_node = {}
                for edge, val in q["halts"].items():
                    if edge in all_incoming:
                        node = all_incoming[edge]
                        total, covered = by_node.get(node, (0, 0))
                        by_node[node] = (total + val, covered + 1)
                for node, (total, covered) in by_node.items():
                    queues.append(
                        {
                            "junction_id": node,
                            "run_id": m["run_id"],
                            "seed": seed,
                            "time_s": q["time_s"],
                            "halted_observed_edges": total,
                            "covered_in_edges": covered,
                            "in_edges": sizes[node],
                            "coverage_fraction": covered / sizes[node],
                        }
                    )
    pd.DataFrame(queues).to_csv(out / "B-queue-auxiliary.csv", index=False)
    bins = (window["end_s"] - window["begin_s"]) // window["bin_s"]
    info = {}
    for name in ("A", "B", "C"):
        panel = pd.concat(assembled[name], ignore_index=True)
        if name in ("B", "C"):
            panel.to_csv(out / f"{name}-long-panel.csv", index=False)
            enrich_profiles(panel, reg_c, out, name)
            frame = profile_features(panel, name, bins)
            frame, eligibility = retain_covered(frame, window["min_covered_bins"])
            eligibility.to_csv(out / f"{name}-train-eligibility.csv")
        else:
            frame = panel
        destination = out / f"{name}-features.csv"
        frame.to_csv(destination, index=False)
        columns = {
            variant: feature_spec(name, bins, variant)
            for variant in (("shape", "magnitude") if name == "C" else ("shape",))
        }
        selected = list(
            set(x for spec in columns.values() for group in spec.values() for x in group)
        )
        summary = {
            "dataset_id": protocol["datasets"][name],
            "model_family": name,
            "network_version": FIXTURE if name == "A" else V2,
            "classification": "SIMULATED_ON_SYNTHETIC" if name == "A" else "SIMULATED_PROVISIONAL",
            "analysis_unit": "independent synthetic scheduled trip per run"
            if name == "A"
            else "same infrastructure profile across distinct runs",
            "features_file": destination.name,
            "features_sha256": sha256(destination),
            "feature_variants": columns,
            "row_count": len(frame),
            "rows_by_split": {k: int(v) for k, v in frame["split"].value_counts().items()},
            "entities": int(frame["entity_id"].nunique()),
            "source_runs": sources[name],
            "missing_counts": {k: int(frame[k].isna().sum()) for k in sorted(selected)},
            "temporal_coverage": window
            if name != "A"
            else {"period_s": 86400, "clock": "synthetic simulation clock, not local time survey"},
            "capacity_status": "UNKNOWN_V2" if name == "B" else "NOT_USED",
            "geo_sources_sha256": {
                p.name: sha256(p)
                for p in (
                    (fixture_net,)
                    if name == "A"
                    else (network, raw, BUNDLE / "detectors.add.xml", FOCUS)
                )
            },
        }
        write_json(out / f"{name}-dataset.json", summary)
        info[name] = {
            k: summary[k] for k in ("row_count", "rows_by_split", "entities", "features_sha256")
        }
    write_json(
        out / "build-summary.json",
        {
            "datasets": info,
            "feature_engineering_wall_s": time.perf_counter() - started,
            "plan_sha256": sha256(PLAN),
        },
    )
    print(json.dumps(info, ensure_ascii=False))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path, help="Verified Phase 03E.2 work directory")
    p.add_argument("output", type=Path)
    a = p.parse_args()
    build(a.source.resolve(), a.output.resolve())


if __name__ == "__main__":
    main()
