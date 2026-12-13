"""Train, evaluate and serve CPU reference models against the sealed offline dataset."""

import argparse
import json
import platform
import re
import subprocess
import threading
import time
from contextlib import contextmanager
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import psutil
import sklearn
from threadpoolctl import threadpool_limits

from scripts.prepare_network import sha256
from scripts.run_smoke import ROOT, write_json
from services.ai_engine.dataset import FEATURES, HORIZONS_S, KEY, aligned_target, disjoint_runs
from services.ai_engine.evaluation import forecast_metrics, metric_frame, paired_run_bootstrap
from services.ai_engine.models import MODEL_IDS, forecast, train_model

MODEL_VERSION = "phase03ab-cpu-v1"
PREDICT_CONTEXT = [
    *KEY,
    "horizon_s",
    "target_end_s",
    "target_mps",
    "speed_mps",
    "density_veh_km",
    "road_type",
    "road_name",
    "demand_trips",
    "demand_profile",
    "congestion_indicator",
    "synthetic_time_of_day_s",
    "split",
]


@contextmanager
def resource_profile():
    proc = psutil.Process()
    stop = threading.Event()
    peak = [proc.memory_info().rss]
    result = {}
    start = time.perf_counter()

    def sample():
        while not stop.wait(0.04):
            peak[0] = max(peak[0], proc.memory_info().rss)

    thread = threading.Thread(target=sample, daemon=True)
    thread.start()
    try:
        yield result
    finally:
        stop.set()
        thread.join()
        peak[0] = max(peak[0], proc.memory_info().rss)
        result.update(wall_s=time.perf_counter() - start, rss_peak_sampled_bytes=peak[0])


def read_dataset(path: Path) -> tuple[pd.DataFrame, dict]:
    metadata = json.loads((path / "dataset.json").read_text(encoding="utf-8"))
    if (
        metadata["schema_version"] != 1
        or metadata["feature_columns"] != FEATURES
        or not re.fullmatch(r"traffic03ab-[0-9a-f]{16}", metadata["dataset_version"])
    ):
        raise ValueError("Dataset schema or version mismatch.")
    run_sets = disjoint_runs(metadata["rows"])
    if run_sets != metadata["split_counts"]:
        raise ValueError("Dataset split count mismatch.")
    data_path = path / "features.parquet"
    if sha256(data_path) != metadata["file_sha256"]["features.parquet"]:
        raise ValueError("Feature table checksum mismatch.")
    data = pd.read_parquet(data_path)
    if (
        not set(KEY + FEATURES).issubset(data.columns)
        or data.duplicated(KEY).any()
        or set(data.dataset_version) != {metadata["dataset_version"]}
        or set(data.network_sha256) != {metadata["network_sha256"]}
    ):
        raise ValueError("Invalid feature schema, key, graph hash or version.")
    expected = {r["run_id"]: r["split"] for r in metadata["rows"]}
    if set(data.run_id) != set(expected) or not data.run_id.map(expected).eq(data["split"]).all():
        raise ValueError("Feature rows disagree with held-out run sets.")
    return data, metadata


def save_artifact(path: Path, model, meta: dict) -> None:
    path.mkdir(parents=True, exist_ok=False)
    blob = path / "model.joblib"
    joblib.dump(model, blob, compress=3)
    write_json(path / "metadata.json", {**meta, "artifact_sha256": sha256(blob)})


def load_artifact(path: Path, *, trusted_local: bool = False):
    if not trusted_local:
        raise ValueError("Only trust joblib from a verified local training run.")
    meta = json.loads((path / "metadata.json").read_text(encoding="utf-8"))
    blob = path / "model.joblib"
    if (
        meta["model_version"] != MODEL_VERSION
        or meta["sklearn_version"] != sklearn.__version__
        or meta["python_version"] != platform.python_version()
        or meta["feature_columns"] != FEATURES
        or meta["model_id"] not in MODEL_IDS
        or meta["artifact_sha256"] != sha256(blob)
    ):
        raise ValueError("Model checksum or runtime/feature version mismatch.")
    return joblib.load(blob), meta


def coverage_rows(aligned: pd.DataFrame, metadata: dict, horizon: int) -> list[dict]:
    rows = []
    per_run = aligned.groupby("run_id", sort=False)
    for row in metadata["rows"]:
        current = per_run.get_group(row["run_id"])
        last_full = row["steps"] // 60 * 60
        possible = current.loc[current.target_end_s <= last_full]
        valid_origin = int(possible.speed_mps.notna().sum())
        valid_target = int(possible.target_mps.notna().sum())
        eligible = int(possible.eligible.sum())
        rows.append(
            {
                "run_id": row["run_id"],
                "split": row["split"],
                "horizon_s": horizon,
                "full_graph_origin_grid_rows": max(0, (last_full - horizon) // 60)
                * metadata["graph_counts"]["edges"],
                "observed_origin_rows": len(possible),
                "valid_current_speed": valid_origin,
                "valid_target_among_observed_origins": valid_target,
                "common_scored_rows": eligible,
                "loss_of_observed_origin_rows": len(possible) - eligible,
                "future_beyond_cutoff_rows": len(current) - len(possible),
            }
        )
    return rows


def learning_curve(train: pd.DataFrame, valid: pd.DataFrame, horizon: int, seed: int) -> list[dict]:
    # Put the first accepted run of each profile first, then the second of each.
    order = (
        train[["run_id", "demand_profile", "random_seed"]]
        .drop_duplicates()
        .sort_values(["demand_profile", "random_seed"])
    )
    order["replicate"] = order.groupby("demand_profile").cumcount()
    order = order.sort_values(["replicate", "demand_profile"]).run_id.tolist()
    sizes = sorted({min(2, len(order)), min(4, len(order)), len(order)})
    result = []
    for size in sizes:
        subset = train.loc[train["run_id"].isin(order[:size])]
        with resource_profile() as r:
            model, _ = train_model("ridge", seed, subset, FEATURES)
        pred = forecast("ridge", model, valid, FEATURES)
        result.append(
            {
                "model_id": "ridge",
                "horizon_s": horizon,
                "evaluation_split": "validation",
                "training_runs": size,
                "training_samples": len(subset),
                "wall_s": r["wall_s"],
                **forecast_metrics(valid["target_mps"], pred),
            }
        )
    return result


def train_all(data_dir: Path, output: Path, seed: int = 381, models: tuple[str, ...] = MODEL_IDS):
    data, metadata = read_dataset(data_dir)
    output.mkdir(parents=True, exist_ok=False)
    git_head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = bool(
        subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip()
    )
    predictions = []
    performance = []
    curves = []
    coverage = []
    with threadpool_limits(limits=2):
        for horizon in HORIZONS_S:
            aligned = aligned_target(data, horizon)
            coverage.extend(coverage_rows(aligned, metadata, horizon))
            scored = aligned.loc[aligned.eligible].copy()
            train = scored.loc[scored["split"] == "train"]
            valid = scored.loc[scored["split"] == "validation"]
            test = scored.loc[scored["split"] == "test"]
            if any(x.empty for x in (train, valid, test)):
                raise ValueError(f"Horizon {horizon} blocked by lack of jointly valid rows.")
            if set(train.run_id) & set(test.run_id) or set(valid.run_id) & set(test.run_id):
                raise ValueError("Cross-split run overlap.")
            curves.extend(learning_curve(train, valid, horizon, seed))
            for name in models:
                with resource_profile() as fit:
                    model, hyper = train_model(name, seed, train, FEATURES)
                with resource_profile() as inference:
                    prediction = forecast(name, model, test, FEATURES)
                against_valid = forecast(name, model, valid, FEATURES)
                latency = []
                small = test.iloc[: min(512, len(test))]
                for _ in range(5):
                    start = time.perf_counter_ns()
                    forecast(name, model, small, FEATURES)
                    latency.append((time.perf_counter_ns() - start) / 1e6)
                meta = {
                    "model_id": name,
                    "model_version": MODEL_VERSION,
                    "dataset_version": metadata["dataset_version"],
                    "network_sha256": metadata["network_sha256"],
                    "git_commit": git_head,
                    "source_dirty": dirty,
                    "python_version": platform.python_version(),
                    "sklearn_version": sklearn.__version__,
                    "random_seed": seed,
                    "horizon_s": horizon,
                    "feature_columns": FEATURES,
                    "training_configuration": {
                        "split": "train",
                        "no_test_tuning": True,
                        "worker_limit": 2,
                        "train_rows": len(train),
                    },
                    "hyperparameters": hyper,
                    "fit": fit,
                    "inference": inference,
                    "inference_512_wall_median_ms": float(np.median(latency)),
                    "small_batch_rows": len(small),
                    "evaluation": {
                        "validation": forecast_metrics(valid.target_mps, against_valid),
                        "test": forecast_metrics(test.target_mps, prediction),
                    },
                }
                model_path = output / "models" / f"h{horizon}-{name}"
                save_artifact(model_path, model, meta)
                restored, _ = load_artifact(model_path, trusted_local=True)
                after = forecast(name, restored, test, FEATURES)
                np.testing.assert_allclose(after, prediction, rtol=0, atol=1e-10)
                performance.append(
                    {
                        "model_id": name,
                        "horizon_s": horizon,
                        "training_seconds": fit["wall_s"],
                        "inference_batch_seconds": inference["wall_s"],
                        "test_rows": len(test),
                        "small_batch_rows": len(small),
                        "batch_median_ms": meta["inference_512_wall_median_ms"],
                        "fit_peak_rss_bytes": fit["rss_peak_sampled_bytes"],
                        "inference_peak_rss_bytes": inference["rss_peak_sampled_bytes"],
                        "bytes": (model_path / "model.joblib").stat().st_size,
                        "save_load_equal": True,
                    }
                )
                for frame, values in ((valid, against_valid), (test, prediction)):
                    predictions.append(
                        frame[PREDICT_CONTEXT].assign(
                            model_id=name,
                            model_version=MODEL_VERSION,
                            dataset_version=metadata["dataset_version"],
                            prediction_mps=values,
                        )
                    )
                print(
                    f"{horizon} {name:22s} test MAE {meta['evaluation']['test']['mae_kmh']:.3f} "
                    f"km/h, n={len(test)}",
                    flush=True,
                )
    output_predictions = pd.concat(predictions, ignore_index=True)
    output_predictions.to_parquet(output / "predictions.parquet", index=False, compression="zstd")
    metrics = metric_frame(output_predictions)
    metrics.to_csv(output / "metrics.csv", index=False)
    pd.DataFrame(coverage).to_csv(output / "coverage.csv", index=False)
    pd.DataFrame(performance).to_csv(output / "performance.csv", index=False)
    pd.DataFrame(curves).to_csv(output / "learning-curve.csv", index=False)
    paired_run_bootstrap(output_predictions).to_csv(
        output / "run-paired-bootstrap.csv", index=False
    )
    write_json(
        output / "evaluation.json",
        {
            "version": MODEL_VERSION,
            "dataset_version": metadata["dataset_version"],
            "git_commit": git_head,
            "source_dirty": dirty,
            "random_seed": seed,
            "tests_reused_for_tuning": False,
            "data_class": "simulated",
            "prediction_sha256": sha256(output / "predictions.parquet"),
            "artifact_count": len(performance),
            "horizons_s": list(HORIZONS_S),
        },
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    fit = sub.add_parser("train")
    fit.add_argument("--dataset", type=Path, required=True)
    fit.add_argument("--target", type=Path, required=True)
    fit.add_argument("--seed", type=int, default=381)
    predict = sub.add_parser("forecast")
    predict.add_argument("--dataset", type=Path, required=True)
    predict.add_argument("--model", type=Path, required=True)
    predict.add_argument("--run-id", required=True)
    predict.add_argument("--at-s", type=int, required=True)
    predict.add_argument("--target", type=Path, required=True)
    predict.add_argument("--trusted-local", action="store_true")
    args = parser.parse_args()
    if args.command == "train":
        train_all(args.dataset, args.target, args.seed)
        return
    data, schema = read_dataset(args.dataset)
    model, meta = load_artifact(args.model, trusted_local=args.trusted_local)
    if (
        meta["dataset_version"] != schema["dataset_version"]
        or meta["network_sha256"] != schema["network_sha256"]
    ):
        raise ValueError("Model and input bundle version mismatch.")
    frame = data.loc[
        (data.run_id == args.run_id) & (data.end_s == args.at_s) & data.speed_mps.notna()
    ]
    if frame.empty:
        raise ValueError("No eligible features at that run and exact interval end.")
    values = forecast(meta["model_id"], model, frame, FEATURES)
    result = frame[KEY].assign(
        horizon_s=meta["horizon_s"],
        prediction_mps=values,
        model_id=meta["model_id"],
        model_version=meta["model_version"],
        dataset_version=meta["dataset_version"],
    )
    if args.target.exists():
        raise FileExistsError(args.target)
    result.to_parquet(args.target, index=False, compression="zstd")


if __name__ == "__main__":
    main()
