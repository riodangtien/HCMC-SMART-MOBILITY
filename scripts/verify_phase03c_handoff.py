"""Exercise the pinned inference engine with simulation inputs and audit a seed perturbation."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.run_smoke import write_json
from services.ai_engine.advanced_inference import ForecastEngine
from services.ai_engine.advanced_train import (
    load_metadata,
    load_split,
    read_json,
    tabular_columns,
    tabular_x,
)
from services.ai_engine.dataset import HORIZONS_S, aligned_target
from services.ai_engine.dataset_v2 import SAFE_FEATURES
from services.ai_engine.evaluation import forecast_metrics
from services.ai_engine.models import create_model


def engine_smoke(training, frame):
    frozen = read_json(training / "frozen-selection.json")
    engine = ForecastEngine.load(training, registry_id=frozen["registry_id"], trusted_local=True)
    sample = frame.loc[frame.speed_mps.notna()].iloc[0]
    features = {
        name: float(sample[name]) if pd.notna(sample[name]) else None for name in SAFE_FEATURES
    }
    request = {
        "edge_id": sample.edge_id,
        "horizon_s": 300,
        "data_version": frozen["data_version"],
        "model_version": frozen["model_version"],
        "graph_sha256": frozen["graph_sha256"],
        "feature_end": "2026-12-13T08:00:00+07:00",
        "as_of": "2026-12-13T08:00:30+07:00",
        "features": features,
    }
    results = engine.batch_predict(
        [
            request,
            {**request, "horizon_s": 900},
            {**request, "features": {**features, "speed_mps": None}},
            {**request, "graph_sha256": "invalid"},
        ]
    )
    assert [r["status"] for r in results] == ["AVAILABLE", "AVAILABLE", "UNKNOWN", "UNAVAILABLE"]
    fallback = ForecastEngine(frozen, {}).predict(request)
    assert fallback["status"] == "FALLBACK" and fallback["speed_mps"] == features["speed_mps"]
    return {
        "statuses": [r["status"] for r in results],
        "fallback": fallback,
        "bundle_registry_id": frozen["registry_id"],
        "edge_id": sample.edge_id,
    }


def tabular_seed_check(training, train, val):
    original = pd.read_parquet(training / "validation-predictions.parquet")
    result = []
    for horizon in HORIZONS_S:
        a = aligned_target(train, horizon)
        b = aligned_target(val, horizon)
        tr, va = a.loc[a.eligible], b.loc[b.eligible]
        for name in ("random-forest", "hist-gradient-boosting"):
            columns = tabular_columns(name)
            source = original.loc[original.model_id.eq(name) & original.horizon_s.eq(horizon)]
            keys = ["run_id", "edge_id", "end_s"]
            old = va[keys].merge(source[keys + ["prediction_mps"]], on=keys, validate="one_to_one")
            assert len(old) == len(va)
            model, _ = create_model(name, 382)
            model.fit(tabular_x(tr, columns), tr.target_mps)
            new = np.maximum(0, model.predict(tabular_x(va, columns)))
            prior = forecast_metrics(va.target_mps, old.prediction_mps)["mae_kmh"]
            repeat = forecast_metrics(va.target_mps, new)["mae_kmh"]
            result.append(
                {
                    "model_id": name,
                    "horizon_s": horizon,
                    "validation_count": len(old),
                    "seed381_mae_kmh": prior,
                    "seed382_mae_kmh": repeat,
                    "delta_mae_kmh": repeat - prior,
                    "max_abs_diff_mps": float(np.abs(new - old.prediction_mps).max()),
                }
            )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("training", type=Path)
    parser.add_argument("output", type=Path)
    opts = parser.parse_args()
    metadata = load_metadata(opts.dataset)
    train = load_split(opts.dataset, metadata, "train")
    val = load_split(opts.dataset, metadata, "validation")
    with threadpool_limits(limits=2):
        write_json(
            opts.output,
            {
                "engine": engine_smoke(opts.training, val),
                "seed_sensitivity_validation_only": tabular_seed_check(opts.training, train, val),
            },
        )
    print("PASS: real-artifact inference, validation-only seed perturbation")


if __name__ == "__main__":
    main()
