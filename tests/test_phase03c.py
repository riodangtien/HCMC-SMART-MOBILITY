"""Regress Phase 03C causal windows, graph alignment, checkpoints and engine contract."""

from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd
import pytest

from scripts.run_smoke import fingerprint, write_json
from services.ai_engine.advanced_inference import MODEL_VERSION, ForecastEngine, verify_registry
from services.ai_engine.advanced_sequence import (
    Panel,
    connected_edges,
    fill_history,
    operators,
    windows,
)
from services.ai_engine.dataset import aligned_target, disjoint_runs
from services.ai_engine.dataset_v2 import SAFE_FEATURES
from services.ai_engine.evaluation import forecast_metrics


def test_version_pin(tmp_path):
    payload = {"model_version": MODEL_VERSION, "model_id": "persistence", "validation_only": True}
    token = fingerprint(payload)
    write_json(tmp_path / "frozen-selection.json", {**payload, "registry_id": token})
    assert verify_registry(tmp_path, token)["model_id"] == "persistence"
    with pytest.raises(ValueError, match="Untrusted"):
        verify_registry(tmp_path, "bad-pin")
    with pytest.raises(ValueError, match="explicit provenance"):
        ForecastEngine.load(tmp_path, registry_id=token)


def test_independent_run_ids_and_seeds():
    entries = [
        {"run_id": split, "split": split, "seed": idx, "demand_sha256": str(idx)}
        for idx, split in enumerate(("train", "validation", "test"))
    ]
    assert disjoint_runs(entries) == {"train": 1, "validation": 1, "test": 1}
    entries[2]["seed"] = entries[0]["seed"]
    with pytest.raises(ValueError, match="unique"):
        disjoint_runs(entries)


def test_exact_target_keys_do_not_join_runs_and_exclude_unknown_origin():
    panel = pd.DataFrame(
        {
            "run_id": ["a", "a", "a", "b"],
            "edge_id": ["e"] * 4,
            "end_s": [60, 120, 360, 420],
            "speed_mps": [0.0, 1.0, 3.0, 4.0],
        }
    )
    aligned = aligned_target(panel, 300).set_index(["run_id", "end_s"])
    assert aligned.loc[("a", 60), "eligible"]
    assert aligned.loc[("a", 60), "target_mps"] == 3
    assert not aligned.loc[("a", 120), "eligible"]


def test_feature_allowlist_rejects_non_operational_inputs():
    assert len(SAFE_FEATURES) == len(set(SAFE_FEATURES))
    assert {"speed_mps", "green_fraction", "incoming_speed"} <= set(SAFE_FEATURES)
    forbidden = {
        "demand_trips",
        "demand_profile",
        "synthetic_time_of_day_s",
        "time_sin",
        "time_cos",
        "target_mps",
        "target_end_s",
        "random_seed",
        "run_id",
        "traffic_signal_state",
    }
    assert forbidden.isdisjoint(SAFE_FEATURES)
    assert not any(name.startswith("profile_") for name in SAFE_FEATURES)


def test_graph_edge_alignment_and_direction():
    turns = pd.DataFrame({"edge_id": ["a", "b", "c"], "next_edge_id": ["b", "c", "d"]})
    near = pd.DataFrame({"source": ["a"], "target": ["c"]})
    train = pd.DataFrame({"edge_id": ["a", "b", "c"], "speed_mps": [1.0, 2.0, np.nan]})
    edges = connected_edges(train, turns, 3)
    assert edges == ["a", "b", "c"]
    incoming, outgoing, spatial = operators(edges, turns, near)
    np.testing.assert_allclose(incoming.sum(axis=1), 1)
    assert incoming[1, 0] == outgoing[0, 1] == 0.5
    assert incoming[0, 1] == 0
    assert spatial[0, 2] == spatial[2, 0] == 0.5


def test_sequence_ends_at_origin_and_exact_horizons():
    raw = np.tile(np.arange(60, dtype=np.float32)[:, None, None], (1, 2, 3))
    ticks = np.arange(60, 3660, 60)
    run = Panel("a", ticks, raw.copy())
    future_changed = Panel("a", ticks, raw.copy())
    future_changed.values[30, 0, :] = 999
    tr = [run, Panel("b", ticks, raw.copy() + 100)]
    means = np.zeros(3)
    std = np.ones(3)
    x, y, origins = windows(tr, means, std, 10)
    assert origins[0] == ("a", 1800)
    assert x[0, 0, 0, 0] == 20
    assert x[0, -1, 0, 0] == 29
    np.testing.assert_array_equal(y[0, 0], [34, 44])
    np.testing.assert_array_equal(x[0], windows([future_changed], means, std, 10)[0][0])
    assert x[origins.index(("b", 1800)), -1, 0, 0] == 129


def test_missing_mask_zero_and_locf_are_distinct():
    history = np.array([[[[0.0, 4.0, 2.0]], [[np.nan, 5.0, 2.0]], [[8.0, 5.0, 2.0]]]])
    mean = np.array([2, 4, 2])
    scale = np.ones(3)
    filled = fill_history(history, mean, scale)
    assert filled[0, 0, 0, [0, 3]].tolist() == [-2.0, 1.0]
    assert filled[0, 1, 0, [0, 3]].tolist() == [0.0, 0.0]
    assert fill_history(history, mean, scale, "locf")[0, 1, 0, 0] == -2
    assert not fill_history(history, mean, scale, mask=False)[..., 3:].any()


def test_deterministic_train_step_and_safe_checkpoint(tmp_path):
    torch = pytest.importorskip("torch")
    from services.ai_engine.advanced_models import EdgeLSTM, EdgeSTGCN, weighted_loss

    torch.set_num_threads(2)
    matrix = np.stack([np.eye(3, dtype=np.float32)] * 3)
    x = torch.rand(2, 10, 3, 6)
    y = torch.zeros(2, 3, 2)
    y[0, 0, 0] = float("nan")
    for factory in (EdgeLSTM, lambda: EdgeSTGCN(matrix)):
        torch.manual_seed(381)
        a = factory()
        torch.manual_seed(381)
        b = factory()
        np.testing.assert_array_equal(a(x).detach(), b(x).detach())
        optimizer = torch.optim.Adam(a.parameters())
        error, count = weighted_loss(a(x), y)
        assert count == 11
        (error / count).backward()
        optimizer.step()
        path = tmp_path / "weights.pt"
        torch.save(a.state_dict(), path)
        b.load_state_dict(torch.load(path, weights_only=True, map_location="cpu"))
        np.testing.assert_array_equal(a(x).detach(), b(x).detach())
        assert all(p.device.type == "cpu" for p in b.parameters())


def test_arima_does_not_fit_across_gaps_or_disjoint_runs():
    pytest.importorskip("torch")
    from services.ai_engine.advanced_models import available_arima

    a = np.array([1, 3, 6, np.nan, 13, 15], dtype=np.float32).reshape(6, 1, 1)
    b = np.array([1, 4, 10, 15, 20, 21], dtype=np.float32).reshape(6, 1, 1)
    fit = available_arima([Panel("a", np.arange(6), a), Panel("b", np.arange(6), b)], 5)
    assert fit[0]["pairs"] == 5
    assert fit[0]["status"] == "FITTED"


def test_metrics_denominator():
    scores = forecast_metrics([0, 1, 2], [1, 1, 1])
    assert scores["mae_kmh"] == pytest.approx(2.4)
    assert scores["mape_n"] == 2
    assert scores["mape_pct"] == 25.0
    assert scores["wape_pct"] == pytest.approx(200 / 3)


class FixedCandidate:
    def predict(self, frame):
        return np.full(len(frame), 1.5)


def test_inference_validation_predict_batch_and_fallback():
    registry = {
        "model_id": "hist-gradient-boosting",
        "network_edge_ids": ["e"],
        "data_version": "v2",
        "graph_sha256": "graph",
    }
    engine = ForecastEngine(registry, {300: FixedCandidate()})
    stamp = datetime(2026, 12, 13, 8, tzinfo=timezone(timedelta(hours=7)))
    good = {
        "edge_id": "e",
        "horizon_s": 300,
        "data_version": "v2",
        "model_version": MODEL_VERSION,
        "graph_sha256": "graph",
        "feature_end": stamp.isoformat(),
        "as_of": stamp.isoformat(),
        "features": dict.fromkeys(SAFE_FEATURES, 0.0),
    }
    assert engine.predict(good)["speed_mps"] == 1.5
    result = engine.batch_predict(
        [
            good,
            {**good, "horizon_s": 900},
            {**good, "features": {}},
            {**good, "features": {"speed_mps": -1}},
            {**good, "features": {"speed_mps": 1, "demand_trips": 5000}},
            {**good, "graph_sha256": "changed"},
            {**good, "as_of": (stamp - timedelta(minutes=1)).isoformat()},
            {**good, "as_of": (stamp + timedelta(minutes=3)).isoformat()},
            {**good, "features": {"speed_mps": 2}},
        ]
    )
    assert [r["status"] for r in result] == [
        "AVAILABLE",
        "FALLBACK",
        "UNKNOWN",
        "UNAVAILABLE",
        "UNAVAILABLE",
        "UNAVAILABLE",
        "UNAVAILABLE",
        "UNAVAILABLE",
        "FALLBACK",
    ]
    assert result[1]["speed_mps"] == 0.0
    assert result[2]["speed_mps"] is None
    assert result[8]["speed_mps"] == 2.0
