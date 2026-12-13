"""Common-cohort prediction metrics and descriptive paired uncertainty."""

import numpy as np
import pandas as pd

MS_TO_KMH = 3.6
MAPE_MIN_MPS = 1.0
FOCUS = {
    "Điện Biên Phủ",
    "Nguyễn Hữu Cảnh",
    "Nguyễn Văn Thương",
    "Xô Viết Nghệ Tĩnh",
    "Nguyễn Gia Trí",
}


def forecast_metrics(truth, prediction) -> dict:
    truth = np.asarray(truth, dtype=float)
    prediction = np.asarray(prediction, dtype=float)
    if truth.ndim != 1 or truth.shape != prediction.shape:
        raise ValueError("Aligned one-dimensional observed and predicted arrays required.")
    if not (np.isfinite(truth).all() and np.isfinite(prediction).all()):
        raise ValueError("Missing values must be excluded by the shared cohort policy.")
    if not len(truth):
        return {
            "n": 0,
            "mae_kmh": None,
            "rmse_kmh": None,
            "mape_pct": None,
            "mape_n": 0,
            "wape_pct": None,
        }
    loss = np.abs(prediction - truth)
    eligible = np.abs(truth) >= MAPE_MIN_MPS
    magnitude = float(np.abs(truth).sum())
    return {
        "n": len(truth),
        "mae_kmh": float(loss.mean() * MS_TO_KMH),
        "rmse_kmh": float(np.sqrt(np.mean(loss**2)) * MS_TO_KMH),
        "mape_pct": float((loss[eligible] / np.abs(truth[eligible])).mean() * 100)
        if eligible.any()
        else None,
        "mape_n": int(eligible.sum()),
        "wape_pct": float(loss.sum() / magnitude * 100) if magnitude else None,
    }


def metric_frame(predictions: pd.DataFrame) -> pd.DataFrame:
    results = []
    partitions = {
        "aggregate": None,
        "by_run": "run_id",
        "by_road_type": "road_type",
        "by_load": "demand_trips",
        "by_profile": "demand_profile",
        "by_congestion": "congestion_indicator",
        "by_focus_road": "focus_group",
        "time_bucket": "clock_bucket",
    }
    data = predictions.assign(
        focus_group=lambda d: d.road_name.where(d.road_name.isin(FOCUS), "other roads"),
        clock_bucket=lambda d: (d.synthetic_time_of_day_s // 1800).map(
            lambda m: f"{m // 2:02d}:{(m % 2) * 30:02d}"
        ),
    )
    primary = ["model_id", "horizon_s", "split"]
    for slice_name, column in partitions.items():
        fields = [*primary, column] if column else primary
        for values, subset in data.groupby(fields, sort=True, dropna=False):
            model, horizon, split = values[:3]
            results.append(
                {
                    "model_id": model,
                    "horizon_s": int(horizon),
                    "split": split,
                    "slice": slice_name,
                    "group": str(values[3]) if column else "all",
                    **forecast_metrics(subset.target_mps, subset.prediction_mps),
                }
            )
    return pd.DataFrame(results)


def paired_run_bootstrap(predictions: pd.DataFrame, seed: int = 381) -> pd.DataFrame:
    test = predictions.loc[predictions["split"] == "test"].copy()
    test["loss_kmh"] = (test.prediction_mps - test.target_mps).abs() * MS_TO_KMH
    summary = test.groupby(["horizon_s", "model_id", "run_id"], as_index=False).loss_kmh.mean()
    rows = []
    for horizon, subset in summary.groupby("horizon_s"):
        paired = subset.pivot(index="run_id", columns="model_id", values="loss_kmh")
        for model in paired.columns.drop("persistence"):
            differences = (paired[model] - paired["persistence"]).dropna()
            number = len(differences)
            lower, upper = None, None
            if number >= 2:
                rng = np.random.default_rng(seed)
                values = differences.to_numpy()
                draws = values[rng.integers(number, size=(4000, number))].mean(axis=1)
                lower, upper = map(float, np.quantile(draws, [0.025, 0.975]))
            rows.append(
                {
                    "horizon_s": int(horizon),
                    "model_id": model,
                    "matched_runs": number,
                    "delta_mae_run_weighted_kmh": float(differences.mean()) if number else None,
                    "bootstrap_lower_kmh": lower,
                    "bootstrap_upper_kmh": upper,
                    "run_deltas": "; ".join(
                        f"{run}={diff:+.4f}" for run, diff in differences.items()
                    ),
                    "inference_status": "DESCRIPTIVE_ONLY",
                }
            )
    return pd.DataFrame(rows)
