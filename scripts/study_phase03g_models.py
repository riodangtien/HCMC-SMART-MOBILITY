"""Preregistered future traffic-state candidate, horizon feasibility, and pinned explanations."""

import argparse
import hashlib
import platform
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import psutil
import sklearn
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from scripts.audit_phase03e3_sources import horizons
from scripts.prepare_network import sha256
from services.ai_engine.advanced_inference import ForecastEngine
from services.ai_engine.dataset_v2 import SAFE_FEATURES
from services.unified.classification import LABELS, OUTPUT_LABELS
from services.unified.common import FORECAST_DATA, FORECAST_MODELS, PLAN, read, write

KEYS = ["run_id", "edge_id", "end_s"]
MODEL = "traffic-state-h5-rule-derived-v1"


def study_data(config):
    file = FORECAST_DATA / "features.parquet"
    meta = read(FORECAST_DATA / "dataset.json")
    if sha256(file) != meta["file_sha256"][file.name]:
        raise ValueError("CLASSIFIER_DATASET_HASH_MISMATCH")
    split = read(FORECAST_DATA / "split.json")["run_sets"]
    raw = pd.read_parquet(
        file,
        columns=[
            *KEYS,
            "split",
            "random_seed",
            "demand_profile",
            "demand_trips",
            *config["features"],
        ],
    )
    if raw.duplicated(KEYS).any() or raw.groupby("random_seed")["split"].nunique().max() != 1:
        raise ValueError("CLASSIFIER_SPLIT_OR_KEY_LEAKAGE")
    for subset, records in split.items():
        expected = {(x["run_id"], x["seed"]) for x in records}
        observed = set(
            raw.loc[raw.split.eq(subset), ["run_id", "random_seed"]]
            .drop_duplicates()
            .itertuples(index=False, name=None)
        )
        if expected != observed:
            raise ValueError("CLASSIFIER_SPLIT_ASSIGNMENT_MISMATCH")
    raw = raw.sort_values(KEYS)
    return raw, meta


def label_vector(value, limit, cfg):
    ratio = value / limit.where(limit.gt(0))
    return np.select(
        [~ratio.ge(0), ratio.lt(cfg["congested_below"]), ratio.lt(cfg["slow_below"])],
        ["UNKNOWN", "CONGESTED", "SLOW"],
        default="CLEAR",
    )


def make_labels(raw, config):
    target = raw.loc[:, [*KEYS, "speed_mps", "speed_limit_mps"]].copy()
    target["truth"] = label_vector(target["speed_mps"], target["speed_limit_mps"], config)
    target["target_end_s"] = target["end_s"]
    target["end_s"] -= config["horizon_s"]
    joined = raw.merge(
        target[[*KEYS, "truth", "target_end_s"]], on=KEYS, how="left", validate="one_to_one"
    )
    joined["truth"] = joined["truth"].fillna("UNKNOWN")
    joined["rule"] = label_vector(joined["speed_mps"], joined["speed_limit_mps"], config)
    return joined


def split_id(frame, features):
    key = frame[[*KEYS, "random_seed", "truth", *features]]
    token = pd.util.hash_pandas_object(key, index=False).to_numpy("uint64")
    return hashlib.sha256(token.astype("<u8").tobytes()).hexdigest()


def scores(table, outputs):
    available = outputs != "UNKNOWN"
    known = table["truth"].ne("UNKNOWN").to_numpy()
    y, p = table.loc[known, "truth"].to_numpy(), outputs[known]
    if not len(y):
        return {"rows": len(table), "known_labels": 0, "predicted": int(available.sum())}
    accepted = p != "UNKNOWN"
    per = precision_recall_fscore_support(y, p, labels=LABELS, zero_division=0, average=None)
    return {
        "rows": len(table),
        "known_labels": len(y),
        "predicted": int(available.sum()),
        "coverage_all": float(available.mean()),
        "coverage_labeled": float(accepted.mean()),
        "abstention_labeled": float(1 - accepted.mean()),
        "accuracy_including_abstentions": float(accuracy_score(y, p)),
        "balanced_accuracy": float(np.mean(per[1][per[3] > 0])),
        "macro_f1": float(f1_score(y, p, labels=LABELS, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(y, p, labels=LABELS, average="weighted", zero_division=0)),
        "answered_accuracy": float(accuracy_score(y[accepted], p[accepted]))
        if accepted.any()
        else None,
        "dangerous_congested_as_clear": int(((y == "CONGESTED") & (p == "CLEAR")).sum()),
        "predicted_with_missing_current_speed": int(
            (available & ~table["speed_mps"].notna()).sum()
        ),
        "classes": {
            label: dict(
                precision=float(per[0][i]),
                recall=float(per[1][i]),
                f1=float(per[2][i]),
                support=int(per[3][i]),
            )
            for i, label in enumerate(LABELS)
        },
    }


def predict(model, table, cfg):
    x = table[cfg["features"]]
    known = table["rule"].ne("UNKNOWN").to_numpy()
    p = np.full((len(table), len(LABELS)), np.nan)
    if known.any():
        order = [list(model.classes_).index(label) for label in LABELS]
        p[known] = model.predict_proba(x.loc[known])[:, order]
    output = np.full(len(table), "UNKNOWN", dtype="<U12")
    eligible = known.copy()
    eligible[known] = p[known].max(axis=1) >= cfg["probability_floor"]
    output[eligible] = np.array(LABELS)[p[eligible].argmax(axis=1)]
    return output, p


def classify(out, config):
    start = time.perf_counter()
    out.mkdir(parents=True)
    raw, meta = study_data(config)
    data = make_labels(raw, config)
    train = data.loc[data.split.eq("train") & data.truth.ne("UNKNOWN") & data.rule.ne("UNKNOWN")]
    validation = data.loc[data.split.eq("validation")].reset_index(drop=True)
    per_run = config["training_per_run_max"]
    sample = pd.concat(
        [
            part.sample(n=min(len(part), per_run), random_state=config["seed"])
            for _, part in train.groupby("run_id", sort=True)
        ]
    )
    if set(sample.truth) != set(LABELS):
        raise ValueError("CLASSIFIER_LACKS_LABELED_SUPPORT")
    features = config["features"]
    seed = config["seed"]
    candidates = {
        "logistic": make_pipeline(
            SimpleImputer(strategy="median"),
            StandardScaler(),
            LogisticRegression(max_iter=200, class_weight="balanced", random_state=seed),
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=48,
            max_depth=14,
            min_samples_leaf=30,
            class_weight="balanced",
            n_jobs=2,
            random_state=seed,
        ),
        "hist_gb": HistGradientBoostingClassifier(
            max_iter=90, max_leaf_nodes=24, min_samples_leaf=60, random_state=seed
        ),
    }
    validation_metrics = {}
    runtimes = {}
    majority = sample.truth.value_counts().idxmax()
    for name, model in candidates.items():
        tick = time.perf_counter()
        model.fit(sample[features], sample.truth)
        validation_metrics[name] = scores(validation, predict(model, validation, config)[0])
        runtimes[name] = time.perf_counter() - tick
    selection = max(candidates, key=lambda name: validation_metrics[name]["macro_f1"])
    model = candidates[selection]
    path = out / "candidate.joblib"
    joblib.dump(model, path, compress=3)
    artifact_hash = sha256(path)
    write(
        out / "validation-lock.json",
        {
            "selection": selection,
            "selection_metrics": validation_metrics,
            "weights_sha256": artifact_hash,
            "majority_label": majority,
            "fit_rows": len(sample),
            "train_dataset_hash": split_id(sample, features),
            "validation_dataset_hash": split_id(validation, features),
            "fit_and_validation_wall_s": runtimes,
            "candidate_only": True,
            "plan_sha256": sha256(PLAN),
        },
    )
    evaluation = data.loc[data.split.eq("test")].reset_index(drop=True)
    availability = evaluation.rule.ne("UNKNOWN")
    predicted, probabilities = predict(model, evaluation, config)
    guesses = {
        "majority": np.where(availability, majority, "UNKNOWN"),
        "rule_persistence": evaluation.rule.to_numpy(),
        selection: predicted,
    }
    for name, candidate in candidates.items():
        if name != selection:
            guesses[name] = predict(candidate, evaluation, config)[0]
    statistics = {name: scores(evaluation, values) for name, values in guesses.items()}
    accuracy_now = scores(evaluation.assign(truth=evaluation.rule), evaluation.rule.to_numpy())
    support = (
        evaluation.assign(prediction=predicted)
        .groupby(["demand_profile", "demand_trips", "rule", "truth", "prediction"], dropna=False)
        .size()
        .rename("n")
        .reset_index()
    )
    support.to_csv(out / "profile-support-confusion.csv", index=False)
    for name, values in guesses.items():
        known = evaluation.truth.ne("UNKNOWN")
        raw_matrix = confusion_matrix(
            evaluation.loc[known, "truth"], values[known], labels=OUTPUT_LABELS
        )[:3]
        normalized = np.divide(
            raw_matrix,
            raw_matrix.sum(axis=1, keepdims=True),
            where=raw_matrix.sum(axis=1, keepdims=True) != 0,
            out=np.zeros_like(raw_matrix, dtype=float),
        )
        pd.DataFrame(raw_matrix, index=LABELS, columns=OUTPUT_LABELS).to_csv(
            out / f"confusion-{name}-raw.csv"
        )
        pd.DataFrame(normalized, index=LABELS, columns=OUTPUT_LABELS).to_csv(
            out / f"confusion-{name}-row-normalized.csv"
        )
    proof = evaluation[
        [*KEYS, "demand_profile", "demand_trips", "target_end_s", "speed_mps", "truth"]
    ].copy()
    proof["prediction"] = predicted
    proof["data_quality_status"] = np.where(
        availability, "SIMULATED_RULE_DERIVED", "ORIGIN_UNKNOWN"
    )
    proof["visual_severity_token"] = "UNKNOWN"
    (
        proof.loc[proof.prediction.ne(proof.truth) & proof.truth.ne("UNKNOWN")]
        .groupby(["truth", "prediction"], group_keys=False)
        .head(15)
        .to_csv(out / "misclassification-examples.csv", index=False)
    )
    usable = np.isfinite(probabilities).all(axis=1) & evaluation.truth.ne("UNKNOWN")
    q = probabilities[usable]
    predicted_class = np.argmax(q, axis=1)
    y = evaluation.loc[usable, "truth"].to_numpy()
    correct = np.array(LABELS)[predicted_class] == y
    confidence = np.max(q, axis=1)
    bands = []
    for lo in np.arange(0, 1, 0.1):
        mask = (confidence >= lo) & (confidence < lo + 0.1 if lo < 0.9 else confidence <= 1)
        if mask.any():
            bands.append(
                {
                    "bin_lower": round(float(lo), 2),
                    "n": int(mask.sum()),
                    "mean_confidence": float(confidence[mask].mean()),
                    "fraction_correct": float(correct[mask].mean()),
                }
            )
    ece = sum(b["n"] * abs(b["mean_confidence"] - b["fraction_correct"]) for b in bands) / max(
        1, len(y)
    )
    pd.DataFrame(bands).to_csv(out / "reliability.csv", index=False)
    write(
        out / "classification-metrics.json",
        {
            "metrics": statistics,
            "current_rule_self_consistency": accuracy_now,
            "current_rule_scope": "Self-consistency only; future task evaluated separately",
            "evaluation_run_count": int(evaluation.run_id.nunique()),
            "candidate": selection,
            "time_horizon_s": config["horizon_s"],
            "uncalibrated_ece": ece,
            "split_digest": {
                s: split_id(data.loc[data.split.eq(s)], features)
                for s in ("train", "validation", "test")
            },
            "train_label_counts": sample.truth.value_counts().to_dict(),
            "wall_s": time.perf_counter() - start,
            "rss_at_end_bytes": psutil.Process().memory_info().rss,
        },
    )
    write(
        out / "candidate-metadata.json",
        {
            "schema_version": 1,
            "model_id": f"{MODEL}-{selection}-{artifact_hash[:12]}",
            "algorithm": selection,
            "task_type": "CLASSIFICATION_FUTURE_RULE_DERIVED",
            "artifact_sha256": artifact_hash,
            "hyperparameters": {
                k: v
                for k, v in model.get_params().items()
                if type(v) in (str, int, float, bool, type(None))
            },
            "dataset_version": meta["dataset_version"],
            "network_sha256": meta["network_sha256"],
            "feature_columns": features,
            "horizon_s": config["horizon_s"],
            "runtime": {"python": platform.python_version(), "scikit_learn": sklearn.__version__},
            "approval": "RESEARCH_CANDIDATE_ONLY",
            "limits": ["synthetic speed ratio labels", "no V/C or field validation"],
        },
    )


def explain(out):
    out.mkdir(parents=True)
    plan = read(PLAN)
    model = ForecastEngine.load(
        FORECAST_MODELS, registry_id=plan["pinned_forecast_registry"], trusted_local=True
    )
    if set(model.loaded) != {300, 900}:
        raise ValueError("PINNED_FORECAST_UNAVAILABLE")
    meta = read(FORECAST_DATA / "dataset.json")
    dataset = FORECAST_DATA / "features.parquet"
    if sha256(dataset) != meta["file_sha256"][dataset.name]:
        raise ValueError("FORECAST_EXPLANATION_DATASET_HASH_MISMATCH")
    raw = pd.read_parquet(dataset, columns=[*KEYS, "split", *SAFE_FEATURES])
    panel = raw.loc[raw.split.eq("test")].sort_values(KEYS)
    groups = {
        "current-speed-indicator": ["speed_mps", "congestion_indicator"],
        "lag-and-rolling": [c for c in SAFE_FEATURES if "lag_" in c or "roll_" in c],
        "neighbors": [
            c for c in SAFE_FEATURES if c.startswith(("incoming_", "outgoing_", "spatial_"))
        ],
        "traffic-exposure": [
            "density_veh_km",
            "vehicle_count_mean",
            "entered_veh",
            "left_veh",
            "waiting_vehicle_s",
        ],
    }
    records = []
    for h in (300, 900):
        target = panel[[*KEYS, "speed_mps"]].rename(columns={"speed_mps": "target"})
        target["end_s"] -= h
        exact = panel.merge(target, on=KEYS, validate="one_to_one").dropna(
            subset=["target", "speed_mps"]
        )
        for run, frame in exact.groupby("run_id", sort=True):
            sample = frame.sample(n=min(3000, len(frame)), random_state=95301).reset_index(
                drop=True
            )
            x = sample[list(SAFE_FEATURES)]
            y = sample.target.to_numpy()
            model0 = model.loaded[h]
            baseline = float(np.abs(model0.predict(x) - y).mean())
            for i, (name, columns) in enumerate(groups.items()):
                for seed in (95331, 95332, 95333):
                    changed = x.copy()
                    order = np.random.default_rng(seed + i).permutation(len(sample))
                    changed.loc[:, columns] = x[columns].to_numpy()[order]
                    impact = float(np.abs(model0.predict(changed) - y).mean()) - baseline
                    records.append(
                        {
                            "model": model.registry["registry_id"],
                            "horizon_s": h,
                            "run_id": run,
                            "repeat_seed": seed,
                            "group": name,
                            "n": len(sample),
                            "baseline_mae_mps": baseline,
                            "permutation_delta_mae_mps": impact,
                        }
                    )
    values = pd.DataFrame(records)
    values.to_csv(out / "within-run-grouped-permutation.csv", index=False)
    values.groupby(["horizon_s", "group"])["permutation_delta_mae_mps"].agg(
        ["median", "min", "max"]
    ).to_csv(out / "permutation-summary.csv")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("classification", "explain", "horizons"))
    p.add_argument("output", type=Path)
    args = p.parse_args()
    with threadpool_limits(limits=2):
        if args.mode == "classification":
            classify(args.output, read(PLAN)["classification"])
        elif args.mode == "explain":
            explain(args.output)
        else:
            args.output.mkdir(parents=True)
            horizons(args.output)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
