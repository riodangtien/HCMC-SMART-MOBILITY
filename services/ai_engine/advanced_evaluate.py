"""Validate the frozen training registry before opening final holdout labels."""

import argparse
import json
from pathlib import Path
from xml.etree import ElementTree

import geopandas as gpd
import joblib
import numpy as np
import pandas as pd
import torch
from threadpoolctl import threadpool_limits

from scripts.prepare_network import sha256
from scripts.run_smoke import ROOT, write_json
from services.ai_engine.advanced_inference import verify_registry
from services.ai_engine.advanced_models import arima_forecast, output
from services.ai_engine.advanced_sequence import panels, windows
from services.ai_engine.advanced_train import (
    IDS,
    PRIMARY,
    TRIALS,
    build_model,
    load_metadata,
    load_split,
    pack_arrays,
    tabular_x,
)
from services.ai_engine.dataset import HORIZONS_S, aligned_target
from services.ai_engine.evaluation import forecast_metrics, metric_frame, paired_run_bootstrap
from services.ai_engine.forecasting import PREDICT_CONTEXT
from services.ai_engine.models import MODEL_IDS


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def preflight(training, dataset, identifier):
    registry = verify_registry(training, identifier)
    for files in ("artifact_manifest", "graph_manifest"):
        for rel, digest in registry[files].items():
            path = (training / rel).resolve()
            if not path.is_relative_to(training.resolve()) or sha256(path) != digest:
                raise ValueError(f"Frozen artifact changed: {rel}")
    if registry["dataset_metadata_sha256"] != sha256(dataset / "dataset.json") or registry[
        "validation_sha256"
    ] != sha256(training / "validation-predictions.parquet"):
        raise ValueError("Dataset or validation output changed since freeze.")
    return registry


def test_predictions(frame, training, edges, matrix):
    parts = []
    for horizon in HORIZONS_S:
        a = aligned_target(frame, horizon)
        a = a.loc[a.eligible]
        for name in MODEL_IDS:
            path = training / "artifacts" / name / str(horizon)
            model = joblib.load(path / "model.joblib")
            meta = read_json(path / "metadata.json")
            prediction = np.maximum(0, model.predict(tabular_x(a, meta["feature_columns"])))
            if not np.isfinite(prediction).all():
                raise ValueError(f"{name} gave nonfinite predictions on the eligible cohort.")
            parts.append(a[PREDICT_CONTEXT].assign(model_id=name, prediction_mps=prediction))
    runs = panels(frame, edges)
    for name in ("lstm", "stgcn"):
        checkpoint = training / "artifacts" / name
        meta = read_json(checkpoint.with_suffix(".json"))
        avg, scale = (
            np.asarray(meta["mean"], dtype=np.float32),
            np.asarray(meta["scale"], dtype=np.float32),
        )
        cfg = meta["config"]
        encoded = windows(runs, avg, scale, cfg["width"], cfg["imputation"], cfg["mask"])
        model = build_model(name, matrix, cfg)
        model.load_state_dict(
            torch.load(checkpoint.with_suffix(".pt"), weights_only=True, map_location="cpu")
        )
        predictions = np.maximum(0, output(model, encoded[0]) * scale[0] + avg[0])
        parts.append(pack_arrays(predictions, encoded, edges, name))
    fit = read_json(training / "artifacts" / "arima.json")["fit"]
    parts.append(pack_arrays(arima_forecast(runs, fit, encoded[2]), encoded, edges, "arima"))
    return pd.concat(parts, ignore_index=True)


def context(frame):
    parts = []
    for horizon in HORIZONS_S:
        a = aligned_target(frame, horizon)
        parts.append(a.loc[a.eligible, PREDICT_CONTEXT])
    return pd.concat(parts, ignore_index=True)


def common_cohort(predictions, ref, names):
    subset = predictions.loc[predictions.model_id.isin(names), IDS + ["model_id", "prediction_mps"]]
    if subset.duplicated(IDS + ["model_id"]).any():
        raise ValueError("Duplicate model prediction key.")
    counts = subset.groupby(IDS, sort=False).size()
    shared = counts[counts == len(names)].reset_index()[IDS]
    if shared.empty:
        raise ValueError("No common eight-model comparison cohort.")
    return subset.merge(shared, on=IDS).merge(ref, on=IDS, validate="many_to_one")


def best_model_deltas(predictions):
    sample = predictions.assign(
        err=(predictions.prediction_mps - predictions.target_mps).abs() * 3.6
    )
    per_run = sample.groupby(["horizon_s", "run_id", "model_id"]).err.mean().unstack("model_id")
    long = []
    for baseline in ["hist-gradient-boosting", "persistence"]:
        for name in PRIMARY:
            if name == baseline:
                continue
            for (horizon, run), value in (per_run[name] - per_run[baseline]).items():
                long.append(
                    {
                        "baseline": baseline,
                        "model_id": name,
                        "horizon_s": horizon,
                        "run_id": run,
                        "delta_mae_kmh": value,
                    }
                )
    return pd.DataFrame(long)


def focus_groups(bundle, osm):
    spec = read_json(ROOT / "datasets/metadata/van-thanh-study.json")["focus"]
    tree = ElementTree.parse(osm)
    positions = {
        node.attrib["id"]: (float(node.attrib["lon"]), float(node.attrib["lat"]))
        for node in tree.findall("node")
    }
    roads = gpd.read_file(bundle / "edges.geojson").to_crs(32648)
    supports = []
    for row in spec:
        coord = positions.get(row["osm_node"])
        if coord:
            points = gpd.GeoSeries(
                gpd.points_from_xy([coord[0]], [coord[1]]), crs="EPSG:4326"
            ).to_crs(32648)
            matches = roads.loc[roads.geometry.distance(points.iloc[0]).le(120), "edge_id"]
            supports.extend({"focus": row["id"], "edge_id": edge} for edge in matches)
    return pd.DataFrame(supports), spec


def focus_metrics(table, focus, spec, cohort):
    results = []
    merged = table.merge(focus, on="edge_id")
    sets = {key: part for key, part in merged.groupby(["model_id", "horizon_s", "focus"])}
    for name in sorted(table.model_id.unique()):
        for horizon in HORIZONS_S:
            for area in spec:
                group = sets.get((name, horizon, area["id"]))
                scores = (
                    forecast_metrics([], [])
                    if group is None
                    else forecast_metrics(group.target_mps, group.prediction_mps)
                )
                results.append(
                    {
                        "cohort": cohort,
                        "model_id": name,
                        "horizon_s": horizon,
                        "focus": area["id"],
                        "name": area["name"],
                        "edges_defined": int(focus.focus.eq(area["id"]).sum()),
                        **scores,
                    }
                )
    return pd.DataFrame(results)


def write_coverage(meta, test, holdout_ref, narrow, test_forecasts, edges, out):
    rows = []
    for item in meta["rows"]:
        audit = item["audit"]
        rows.append(
            {
                "run_id": item["run_id"],
                "split": item["split"],
                "profile": item["profile"],
                "trips": item["trips"],
                "teleports": item["teleports"],
                "unfinished": item["unfinished"],
                **audit,
            }
        )
    pd.DataFrame(rows).to_csv(out / "run-data-quality.csv", index=False)

    rows = []
    test_runs = [r for r in meta["rows"] if r["split"] == "test"]
    lookup = {r["run_id"]: r for r in test_runs}
    for name, frame in (
        ("full-network", holdout_ref),
        ("common-eight", narrow),
        ("eligible-on-subgraph", holdout_ref.loc[holdout_ref.edge_id.isin(edges)]),
    ):
        counts = frame.drop_duplicates(IDS).groupby(["run_id", "horizon_s"]).size()
        for run in lookup:
            for horizon in HORIZONS_S:
                minutes = max(0, lookup[run]["steps"] // 60 - horizon // 60)
                n_edges = meta["graph_counts"]["edges"] if name == "full-network" else len(edges)
                n = int(counts.get((run, horizon), 0))
                possible = minutes * n_edges
                rows.append(
                    {
                        "cohort": name,
                        "run_id": run,
                        "horizon_s": horizon,
                        "grid_n": possible,
                        "observed_joint_n": n,
                        "grid_coverage_pct": 100 * n / possible,
                    }
                )
    pd.DataFrame(rows).to_csv(out / "coverage.csv", index=False)
    panel = test.groupby("edge_id", as_index=False).speed_mps.agg(
        current_speed_n="count", stored_rows="size"
    )
    panel = panel.assign(in_graph=panel.edge_id.isin(edges))
    panel.to_csv(out / "edge-coverage.csv", index=False)
    counts = test_forecasts.groupby(["model_id", "horizon_s"]).size().rename("forecast_n")
    counts.to_csv(out / "model-coverage-counts.csv")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("training", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--registry-id", required=True)
    parser.add_argument("--bundle", type=Path, default=ROOT / "datasets/processed/van-thanh-v2")
    parser.add_argument("--osm", type=Path, default=ROOT / "datasets/raw/van-thanh.osm.xml")
    opts = parser.parse_args()
    frozen = preflight(opts.training, opts.dataset, opts.registry_id)
    meta = load_metadata(opts.dataset)
    if opts.output.exists():
        raise FileExistsError(opts.output)
    edges = read_json(opts.training / "graph.json")["edges"]
    matrix = np.load(opts.training / "graph-operators.npy", allow_pickle=False)
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    focus, spec = focus_groups(opts.bundle, opts.osm)
    test = load_split(opts.dataset, meta, "test")
    with threadpool_limits(limits=2):
        predictions = test_predictions(test, opts.training, edges, matrix)
    ref = context(test)
    full = common_cohort(predictions, ref, MODEL_IDS)
    narrow = common_cohort(predictions, ref, PRIMARY)
    valid = pd.read_parquet(opts.training / "validation-predictions.parquet")
    val_ref = valid.loc[valid.model_id.eq("persistence"), PREDICT_CONTEXT].copy()
    val_ref["synthetic_time_of_day_s"] = val_ref.synthetic_time_of_day_s.astype(int)
    ablations = common_cohort(
        valid, val_ref, (*TRIALS, "hist-gradient-boosting", "histgb-no-neighbors")
    )
    opts.output.mkdir(parents=True, exist_ok=False)
    for name, data in (("full-network", full), ("common-eight", narrow)):
        metric_frame(data).to_csv(opts.output / f"{name}-metrics.csv", index=False)
        data.to_parquet(
            opts.output / f"{name}-predictions.parquet", index=False, compression="zstd"
        )
    metric_frame(ablations).to_csv(opts.output / "ablation-metrics.csv", index=False)
    paired_run_bootstrap(narrow).to_csv(opts.output / "paired-run-bootstrap.csv", index=False)
    best_model_deltas(narrow).to_csv(opts.output / "paired-run-deltas.csv", index=False)
    pd.concat(
        [
            focus_metrics(full, focus, spec, "full-network"),
            focus_metrics(narrow, focus, spec, "common-eight"),
        ]
    ).to_csv(opts.output / "focus-metrics.csv", index=False)
    focus.to_csv(opts.output / "focus-edge-membership.csv", index=False)
    write_coverage(meta, test, ref, narrow, predictions, edges, opts.output)
    write_json(
        opts.output / "holdout-opening.json",
        {
            "registry_id": opts.registry_id,
            "data_version": meta["dataset_version"],
            "holdout_runs": [r["run_id"] for r in meta["rows"] if r["split"] == "test"],
            "selected_model": frozen["model_id"],
            "validation_only_selection": True,
            "common_keys": narrow.groupby("horizon_s").size().floordiv(len(PRIMARY)).to_dict(),
            "selection_sha256": sha256(opts.training / "frozen-selection.json"),
        },
    )
    print("HOLDOUT SCORED", opts.output, flush=True)


if __name__ == "__main__":
    main()
