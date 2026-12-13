from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scripts.generate_traffic_batch import quality, validate_plan
from services.ai_engine.dataset import (
    FEATURES,
    aligned_target,
    audit_frame,
    disjoint_runs,
    graph_inputs,
    past_features,
)
from services.ai_engine.evaluation import forecast_metrics, paired_run_bootstrap
from services.ai_engine.forecasting import load_artifact, read_dataset, save_artifact
from services.ai_engine.models import HistoricMedian, forecast, train_model

ROOT = Path(__file__).resolve().parents[1]


def row(end: int, speed: float | None, edge: str = "a", run: str = "r"):
    return {
        "run_id": run,
        "edge_id": edge,
        "end_s": end,
        "begin_s": end - 60,
        "vehicle_seconds": 30,
        "speed_mps": speed,
        "density_veh_km": 3.0,
        "entered_veh": 2,
        "left_veh": 1,
        "waiting_vehicle_s": 1.0,
    }


def test_source_audit_tracks_null_zero_and_partial():
    frame = pd.DataFrame([row(60, 0), row(120, None), row(180, 50), row(182, 2)])
    frame.loc[3, "begin_s"] = 180
    result = audit_frame(frame, {"a", "b"}, 182)
    assert result["speed_zero_valid_rows"] == 1
    assert result["speed_null_rows"] == 1
    assert result["speed_invalid_rows"] == 1
    assert result["partial_endpoints_s"] == [182]
    assert result["absent_full_grid_rows"] == 3 and result["full_interval_rows"] == 3
    with pytest.raises(ValueError, match="Missing edge-series"):
        audit_frame(frame.drop(columns="vehicle_seconds"), {"a", "b"}, 182)


def test_lags_stay_at_or_before_cutoff_and_do_not_skip_gaps():
    first = pd.DataFrame([row(60, 5), row(180, 9), row(240, 4), row(480, 8)])
    altered = first.copy()
    altered.loc[altered.end_s > 180, "speed_mps"] = 44
    f1, f2 = [past_features(x) for x in (first, altered)]
    pd.testing.assert_frame_equal(f1[f1.end_s <= 180], f2[f2.end_s <= 180])
    index = f1.loc[f1.end_s == 180].iloc[0]
    assert np.isnan(index.speed_lag_1)
    assert index.speed_lag_2 == 5 and index.speed_roll_mean == 7
    with pytest.raises(ValueError, match="Duplicate"):
        past_features(pd.concat([first, first]))


def test_horizon_exact_and_no_crossing_run_or_edge():
    f = pd.DataFrame(
        [
            row(60, 5),
            row(360, 8),
            row(960, 2),
            row(60, 2, run="next"),
            row(420, 9, run="next"),
            row(60, 15, edge="b"),
        ]
    )
    assert aligned_target(f, 300).loc[0, "target_mps"] == 8
    s = aligned_target(f, 900)
    assert s.loc[0, "target_mps"] == 2 and not s.loc[3, "eligible"] and not s.loc[5, "eligible"]
    with pytest.raises(ValueError, match="horizons"):
        aligned_target(f, 1800)


def test_split_rejects_repeated_run_seed_and_demand():
    entries = [
        {"run_id": f"r{i}", "split": s, "seed": i, "demand_sha256": str(i)}
        for i, s in enumerate(("train", "validation", "test"))
    ]
    assert disjoint_runs(entries) == {"train": 1, "validation": 1, "test": 1}
    for flag in ("run_id", "seed", "demand_sha256"):
        conflicting = [*entries[:2], {**entries[2], flag: entries[0][flag]}]
        with pytest.raises(ValueError, match="unique"):
            disjoint_runs(conflicting)


def test_dataset_version_validation(tmp_path):
    (tmp_path / "dataset.json").write_text(
        '{"schema_version":1,"feature_columns":[],"dataset_version":"tampered"}'
    )
    with pytest.raises(ValueError, match="version"):
        read_dataset(tmp_path)


@pytest.mark.skipif(
    not (ROOT / "outputs/phase02-forecast-handoff/edge-features.parquet").exists(),
    reason="The original published Phase 02 forecast handoff is required.",
)
def test_graph_id_alignment():
    graph = graph_inputs(
        ROOT / "outputs/phase02-forecast-handoff", ROOT / "datasets/processed/van-thanh-v2"
    )
    edges = graph["edges"]
    assert edges.edge_index.tolist() == list(range(1942))
    assert sorted(edges.edge_id) == edges.edge_id.tolist()
    assert set(graph["adjacency"].next_edge_id).issubset(set(edges.edge_id))
    assert len(graph["adjacency"]) == 2926
    assert not (graph["spatial"].source == graph["spatial"].target).any()


def test_models_train_save_load_and_seed(tmp_path):
    import platform

    import sklearn

    rows = 72
    frame = pd.DataFrame({field: np.linspace(1, 10, rows) for field in FEATURES})
    frame["edge_id"] = ["a"] * 36 + ["b"] * 36
    frame["synthetic_time_of_day_s"] = np.arange(rows) * 60
    frame["target_mps"] = frame.speed_mps * 0.5 + 2
    for name in (
        "persistence",
        "historical-median",
        "ridge",
        "random-forest",
        "hist-gradient-boosting",
    ):
        left, _ = train_model(name, 381, frame, FEATURES)
        right, _ = train_model(name, 381, frame, FEATURES)
        expected = forecast(name, left, frame, FEATURES)
        np.testing.assert_allclose(
            forecast(name, right, frame, FEATURES), expected, atol=1e-10, rtol=0
        )
        path = tmp_path / name
        save_artifact(
            path,
            left,
            {
                "model_version": "phase03ab-cpu-v1",
                "sklearn_version": sklearn.__version__,
                "python_version": platform.python_version(),
                "model_id": name,
                "feature_columns": FEATURES,
            },
        )
        with pytest.raises(ValueError, match="trusted|trust"):
            load_artifact(path)
        loaded, _ = load_artifact(path, trusted_local=True)
        np.testing.assert_allclose(
            forecast(name, loaded, frame, FEATURES), expected, atol=1e-10, rtol=0
        )
    unknown = pd.DataFrame({"edge_id": ["other"], "synthetic_time_of_day_s": [1000]})
    model = HistoricMedian().fit(frame, frame.target_mps)
    assert model.predict(unknown)[0] == float(frame.target_mps.median())


def test_metrics_near_zero_and_cluster_counts():
    m = forecast_metrics([0, 0.5, 2], [1, 1.5, 3])
    assert m["mae_kmh"] == pytest.approx(3.6)
    assert m["rmse_kmh"] == pytest.approx(3.6)
    assert m["mape_n"] == 1 and m["mape_pct"] == pytest.approx(50)
    assert m["wape_pct"] == pytest.approx(120)
    assert forecast_metrics([0], [2])["mape_pct"] is None
    f = pd.DataFrame(
        [
            {
                "run_id": x,
                "split": "test",
                "horizon_s": 300,
                "model_id": name,
                "target_mps": 5,
                "prediction_mps": 6 if name == "persistence" else 5.5,
            }
            for x in ("r1", "r2")
            for name in ("persistence", "ridge")
            for _ in range(40)
        ]
    )
    out = paired_run_bootstrap(f)
    assert out.iloc[0].matched_runs == 2
    assert out.iloc[0].delta_mae_run_weighted_kmh == pytest.approx(-1.8)


def test_batch_gate_retains_failed_runs_and_rejects_duplicates():
    import json

    plan = json.loads((ROOT / "simulation/configs/phase03ab-pilot.json").read_text())
    validate_plan(plan)
    assert quality({"status": "failed", "errors": ["socket lost"]}, plan["quality"]) == [
        "socket lost"
    ]
    data = {
        "status": "completed",
        "kpi": {
            "scheduled_vehicles": 500,
            "completion_rate": 0.90,
            "teleport_starts": 40,
            "collision_vehicle_involvements": 2,
        },
    }
    assert len(quality(data, plan["quality"])) == 3
    plan["cases"][1]["fallback_seed"] = plan["cases"][0]["seed"]
    with pytest.raises(ValueError, match="unique"):
        validate_plan(plan)
