"""Fit and freeze offline Phase 03C candidates using train and validation only."""

import argparse
import json
import platform
import time
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
import torch
from threadpoolctl import threadpool_limits

from scripts.prepare_network import sha256
from scripts.run_smoke import fingerprint, write_json
from services.ai_engine.advanced_models import (
    EdgeLSTM,
    EdgeSTGCN,
    arima_forecast,
    available_arima,
    fit_neural,
    output,
)
from services.ai_engine.advanced_sequence import (
    connected_edges,
    normalizer,
    operators,
    panels,
    windows,
)
from services.ai_engine.dataset import HORIZONS_S, KEY, aligned_target, disjoint_runs
from services.ai_engine.dataset_v2 import SAFE_FEATURES
from services.ai_engine.evaluation import forecast_metrics
from services.ai_engine.forecasting import PREDICT_CONTEXT, resource_profile, save_artifact
from services.ai_engine.models import MODEL_IDS, create_model

VERSION = "phase03c-v2-cpu-1"
BASE_SEED = 381
NEIGHBORS = {
    "incoming_speed",
    "outgoing_speed",
    "spatial_speed",
    "incoming_sample_count",
    "outgoing_sample_count",
    "spatial_sample_count",
}
READ_COLUMNS = sorted(
    set(PREDICT_CONTEXT + SAFE_FEATURES + ["dataset_version", "network_sha256"])
    - {"horizon_s", "target_end_s", "target_mps"}
)
DEFAULT = {"width": 15, "mask": True, "imputation": "mean", "graph": "multirel"}
TRIALS = {
    "lstm": DEFAULT,
    "stgcn": DEFAULT,
    "stgcn-temporal": {**DEFAULT, "graph": "temporal"},
    "stgcn-directed": {**DEFAULT, "graph": "directed"},
    "stgcn-no-mask": {**DEFAULT, "mask": False},
    "stgcn-locf": {**DEFAULT, "imputation": "locf"},
    "stgcn-window-10": {**DEFAULT, "width": 10},
    "stgcn-window-30": {**DEFAULT, "width": 30},
    "lstm-window-10": {**DEFAULT, "width": 10},
    "lstm-window-30": {**DEFAULT, "width": 30},
    "stgcn-fewer-runs": {**DEFAULT, "runs": 8},
    "lstm-seed-382": {**DEFAULT, "seed": 382},
    "stgcn-seed-382": {**DEFAULT, "seed": 382},
}
PRIMARY = (*MODEL_IDS, "arima", "lstm", "stgcn")
IDS = [*KEY, "horizon_s"]


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_metadata(path):
    meta = read_json(path / "dataset.json")
    registration = read_json(path / "v2-registration.json")
    actual = disjoint_runs(meta["rows"])
    if (
        actual != meta["split_counts"]
        or not meta["dataset_version"].startswith("traffic03c-v2-")
        or meta["dataset_version"] != registration["data_version"]
        or registration["safe_features"] != SAFE_FEATURES
    ):
        raise ValueError("V2 metadata mismatch.")
    sets = {split: {r["run_id"] for r in meta["rows"] if r["split"] == split} for split in actual}
    if sets != {split: set(ids) for split, ids in registration["split_run_ids"].items()}:
        raise ValueError("Registration does not match dataset run partition.")
    if set.union(*sets.values()) & set(registration["legacy_test_excluded"]):
        raise ValueError("Previously published Phase 03AB test leaked.")
    for part, digest in meta["file_sha256"].items():
        if sha256(path / part) != digest:
            raise ValueError(f"Dataset digest changed: {part}")
    return meta


def load_split(path, meta, split):
    data = pd.read_parquet(
        path / "features.parquet", columns=READ_COLUMNS, filters=[("split", "==", split)]
    )
    expected = {r["run_id"] for r in meta["rows"] if r["split"] == split}
    if (
        set(data.run_id) != expected
        or data.duplicated(KEY).any()
        or set(data.dataset_version) != {meta["dataset_version"]}
        or set(data.network_sha256) != {meta["network_sha256"]}
        or not data.end_s.mod(60).eq(0).all()
    ):
        raise ValueError("Rows do not match sealed minute keys and metadata.")
    return data


def tabular_columns(name):
    if name == "persistence":
        return ["speed_mps"]
    if name == "historical-median":
        return ["edge_id", "synthetic_time_of_day_s"]
    if name == "histgb-no-neighbors":
        return [f for f in SAFE_FEATURES if f not in NEIGHBORS]
    return SAFE_FEATURES


def tabular_x(frame, features):
    columns = frame[features]
    return columns if "edge_id" in features else columns.astype(float)


def estimate(call):
    result = []
    for _ in range(3):
        start = time.perf_counter()
        call()
        result.append((time.perf_counter() - start) * 1000)
    return float(np.median(result))


def tabular_train(train, validation, target, common_meta, predictions):
    resources = []
    for horizon in HORIZONS_S:
        a = aligned_target(train, horizon)
        b = aligned_target(validation, horizon)
        usable, valid = a.loc[a.eligible], b.loc[b.eligible]
        for name in (*MODEL_IDS, "histgb-no-neighbors"):
            features = tabular_columns(name)
            model, hyper = create_model(
                "hist-gradient-boosting" if name == "histgb-no-neighbors" else name, BASE_SEED
            )
            with resource_profile() as profile:
                model.fit(tabular_x(usable, features), usable.target_mps.to_numpy())
            xv = tabular_x(valid, features)
            pred = np.maximum(model.predict(xv), 0)
            if not np.isfinite(pred).all():
                raise ValueError("Nonfinite tabular forecast.")
            predictions.append(valid[PREDICT_CONTEXT].assign(prediction_mps=pred, model_id=name))
            path = target / "artifacts" / name / str(horizon)
            save_artifact(
                path,
                model,
                {
                    **common_meta,
                    "model_id": name,
                    "horizon_s": horizon,
                    "feature_columns": features,
                    "hyperparameters": hyper,
                    "seed": BASE_SEED,
                    "fit_rows": len(usable),
                },
            )
            resources.append(
                {
                    "model_id": name,
                    "horizon_s": horizon,
                    "device": "cpu",
                    "batch_unit": "tabular edge-rows",
                    "batch_n": min(512, len(xv)),
                    "infer_median_ms": estimate(lambda m=model, x=xv: m.predict(x.iloc[:512])),
                    "artifact_bytes": (path / "model.joblib").stat().st_size,
                    **profile,
                }
            )
    return resources


def pack_arrays(array, encoded, edges, name):
    ids = pd.MultiIndex.from_tuples(encoded[2], names=["run_id", "end_s"]).to_frame(index=False)
    table = ids.loc[ids.index.repeat(len(edges))].reset_index(drop=True)
    table["edge_id"] = np.tile(edges, len(ids))
    parts = []
    for i, horizon in enumerate(HORIZONS_S):
        piece = table.assign(
            horizon_s=horizon,
            target_mps=encoded[1][:, :, i].ravel(),
            prediction_mps=array[:, :, i].ravel(),
            model_id=name,
        )
        parts.append(piece.dropna(subset=["target_mps", "prediction_mps"]))
    return pd.concat(parts, ignore_index=True)


def build_model(name, matrix, params):
    return EdgeLSTM() if name.startswith("lstm") else EdgeSTGCN(matrix, graph=params["graph"])


def train_sequences(train, val, edges, matrix, target, common_meta, predictions):
    resources, histories, checkpoints, replay = [], [], {}, {}
    train_runs, val_runs = panels(train, edges), panels(val, edges)
    mean, scale = normalizer(train_runs)
    base_validation = windows(val_runs, mean, scale, DEFAULT["width"])
    with resource_profile() as fit:
        arima = available_arima(train_runs)
    arima_path = target / "artifacts" / "arima.json"
    write_json(arima_path, {**common_meta, "edge_ids": edges, "fit": arima, "order": [1, 1, 0]})
    arv = arima_forecast(val_runs, arima, base_validation[2])
    predictions.append(pack_arrays(arv, base_validation, edges, "arima"))
    resources.append(
        dict(
            model_id="arima",
            device="cpu",
            batch_n=min(16, len(base_validation[2])),
            batch_unit="minutes x 64 edges",
            artifact_bytes=arima_path.stat().st_size,
            infer_median_ms=estimate(
                lambda: arima_forecast(val_runs, arima, base_validation[2][:16])
            ),
            **fit,
        )
    )
    for name, cfg in TRIALS.items():
        seed = cfg.get("seed", BASE_SEED)
        torch.manual_seed(seed)
        chosen = train_runs
        if "runs" in cfg:
            # Same deterministic trial for both replay and initial training.
            chosen = train_runs[: cfg["runs"]]
        avg, std = normalizer(chosen)
        args = [avg, std, cfg["width"], cfg["imputation"], cfg["mask"]]
        tr = windows(chosen, *args)
        va = windows(val_runs, *args)
        candidate = build_model(name, matrix, cfg)
        with resource_profile() as fit:
            history, epoch = fit_neural(candidate, tr, va, seed, avg[0], std[0])
        pred = np.maximum(0, output(candidate, va[0]) * std[0] + avg[0])
        predictions.append(pack_arrays(pred, va, edges, name))
        path = target / "artifacts" / f"{name}.pt"
        torch.save(candidate.state_dict(), path)
        checkpoint = {
            **common_meta,
            "model_id": name,
            "seed": seed,
            "best_epoch": epoch,
            "train_runs": [p.run_id for p in chosen],
            "mean": avg.tolist(),
            "scale": std.tolist(),
            "config": cfg,
            "artifact_sha256": sha256(path),
            "hidden_size": 16,
            "batch": 16,
            "epochs_max": 9,
            "optimizer": "Adam",
            "learning_rate": 0.004,
            "gradient_clip": 1.0,
            "early_stop_patience": 3,
            "output_horizons_s": list(HORIZONS_S),
        }
        write_json(path.with_suffix(".json"), checkpoint)
        checkpoints[name] = checkpoint
        histories.extend({"model_id": name, **row} for row in history)
        verify = build_model(name, matrix, cfg)
        verify.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
        np.testing.assert_array_equal(output(candidate, va[0][:16]), output(verify, va[0][:16]))
        if name in ("lstm", "stgcn"):
            torch.manual_seed(seed)
            repeated = build_model(name, matrix, cfg)
            fit_neural(repeated, tr, va, seed, avg[0], std[0])
            diff = float(np.abs(output(repeated, va[0]) - output(candidate, va[0])).max() * std[0])
            if diff > 1e-6:
                raise ValueError(f"Same-seed replay diff: {name}={diff}")
            replay[name] = {"max_abs_difference_mps": diff, "status": "PASS"}
        resources.append(
            dict(
                model_id=name,
                device="cpu",
                batch_n=min(16, len(va[0])),
                batch_unit="minutes x 64 edges",
                artifact_bytes=path.stat().st_size,
                infer_median_ms=estimate(lambda m=candidate, x=va[0]: output(m, x[:16])),
                **fit,
            )
        )
        print(name, epoch, round(history[epoch - 1]["validation_l1_normalized"], 5), flush=True)
    write_json(target / "reproducibility.json", replay)
    pd.DataFrame(histories).to_csv(target / "training-loss.csv", index=False)
    return resources, checkpoints


def selection(valid, resources, meta):
    full = valid[valid.model_id.isin(MODEL_IDS)]
    rows = []
    for (name, horizon), section in full.groupby(["model_id", "horizon_s"]):
        metrics = forecast_metrics(section.target_mps, section.prediction_mps)
        congested = section.loc[section.congestion_indicator.eq(1)]
        row = {
            "model_id": name,
            "horizon_s": horizon,
            **metrics,
            "congested_mae_kmh": forecast_metrics(congested.target_mps, congested.prediction_mps)[
                "mae_kmh"
            ],
        }
        rows.append(row)
    frame = pd.DataFrame(rows)
    limits = pd.DataFrame(resources)
    timings = limits[limits.model_id.isin(MODEL_IDS)].groupby("model_id").infer_median_ms.max()
    average = frame.groupby("model_id").mae_kmh.mean()
    congested = frame.groupby("model_id").congested_mae_kmh.mean()
    base = "hist-gradient-boosting"
    acceptable = [
        name
        for name in MODEL_IDS
        if timings[name] <= 20.0
        and (pd.isna(congested[base]) or congested[name] <= congested[base] + 0.25)
    ]
    better = [name for name in acceptable if average[name] <= average[base] - 0.10]
    if better:
        winner = min(better, key=average.get)
    elif base in acceptable:
        winner = base
    else:
        winner = min(acceptable or ["persistence"], key=average.get)
    return {
        "model_id": winner,
        "fallback": "persistence",
        "model_version": VERSION,
        "data_version": meta["dataset_version"],
        "graph_sha256": meta["network_sha256"],
        "criterion": "full-network eligibility; mean H5/H15 validation MAE; improvement >=0.10 "
        "km/h vs provisional HistGB; congestion tolerance 0.25 km/h; "
        "max 20 ms per 512 edge rows on CPU; if HistGB fails pick best eligible",
        "valid_counts_same": bool(frame.groupby("horizon_s").n.nunique().eq(1).all()),
        "validation_only": True,
        "validation_scores": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("output", type=Path)
    opts = parser.parse_args()
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    target = opts.output
    meta = load_metadata(opts.dataset)
    target.mkdir(parents=True, exist_ok=False)
    (target / "artifacts").mkdir()
    train = load_split(opts.dataset, meta, "train")
    val = load_split(opts.dataset, meta, "validation")
    adjacency = pd.read_parquet(opts.dataset / "directed-adjacency.parquet")
    spatial = pd.read_parquet(opts.dataset / "spatial-neighbors.parquet")
    edges = connected_edges(train, adjacency)
    matrix = operators(edges, adjacency, spatial)
    np.save(target / "graph-operators.npy", matrix, allow_pickle=False)
    common_meta = {
        "model_version": VERSION,
        "data_version": meta["dataset_version"],
        "graph_sha256": meta["network_sha256"],
        "torch_version": torch.__version__,
        "python_version": platform.python_version(),
        "sklearn_version": sklearn.__version__,
    }
    write_json(
        target / "graph.json",
        {
            **common_meta,
            "edges": edges,
            "index_sha256": fingerprint(edges),
            "operator_sha256": sha256(target / "graph-operators.npy"),
            "relation_off_diagonal": (np.count_nonzero(matrix, axis=(1, 2)) - len(edges)).tolist(),
            "selected_using": "train speed observation counts and weak directed-turn connectivity",
        },
    )
    predictions = []
    with threadpool_limits(limits=2):
        resources = tabular_train(train, val, target, common_meta, predictions)
        sequence_resources, _ = train_sequences(
            train, val, edges, matrix, target, common_meta, predictions
        )
    resources.extend(sequence_resources)
    combined = pd.concat(predictions, ignore_index=True)
    # Store validation predictions for an independent audit before final scoring is permitted.
    combined.to_parquet(target / "validation-predictions.parquet", index=False, compression="zstd")
    pd.DataFrame(resources).to_csv(target / "resource-benchmark.csv", index=False)
    frozen = selection(combined, resources, meta)
    frozen["network_edge_ids"] = sorted(train.edge_id.unique().tolist())
    frozen["artifact_manifest"] = {
        str(p.relative_to(target).as_posix()): sha256(p)
        for p in sorted((target / "artifacts").rglob("*"))
        if p.is_file()
    }
    frozen["graph_manifest"] = {
        name: sha256(target / name) for name in ("graph.json", "graph-operators.npy")
    }
    frozen["validation_sha256"] = sha256(target / "validation-predictions.parquet")
    frozen["dataset_metadata_sha256"] = sha256(opts.dataset / "dataset.json")
    frozen["registry_id"] = fingerprint(frozen)
    write_json(target / "frozen-selection.json", frozen)
    print("FROZEN", frozen["registry_id"], frozen["model_id"], flush=True)


if __name__ == "__main__":
    main()
