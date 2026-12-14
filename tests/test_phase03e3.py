import json
import math

import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import adjusted_rand_score, silhouette_score

from scripts.prepare_network import sha256
from scripts.run_phase03e3 import replay_matrix, verify
from services.clustering.contracts import validate_citizen, validate_infrastructure
from services.clustering.features import (
    META,
    behavior,
    chains,
    circle,
    feature_spec,
    measure_panel,
    profile_features,
    retain_covered,
    validate_columns,
)
from services.clustering.model import (
    aggregate,
    assign,
    fit,
    fit_preprocessor,
    metrics,
    profile,
    transform,
)

SPEC = feature_spec("A", 6)
SETTINGS = {
    "seed": 88,
    "ward_max_rows": 100,
    "silhouette_max_rows": 100,
    "categorical_weight": 0.7,
    "cyclic_weight": 0.75,
}
WINDOW = {
    "begin_s": 1800,
    "end_s": 3000,
    "bin_s": 600,
    "simulated_peak_start_s": 2260,
    "simulated_peak_end_s": 2650,
}


def sample():
    records = []
    for i in range(12):
        values = (
            f"id-{i}",
            f"id-{i}",
            "run-1",
            1,
            "train",
            "fixture",
            "SIMULATED_ON_SYNTHETIC",
            float(i * 160),
            10.0 if i < 5 else 30.0,
            float(i % 2),
            math.sin(i / 4),
            math.cos(i / 4),
            "motorcycle" if i % 2 else "car",
        )
        records.append(
            dict(
                zip(
                    (*META, *SPEC["numeric"], *SPEC["cyclic"], *SPEC["categories"]),
                    values,
                    strict=True,
                )
            )
        )
    return pd.DataFrame(records)


def test_circular_time_and_bad_timestamp():
    a, b = np.array(circle(86399)), np.array(circle(1))
    assert np.linalg.norm(a - b) < 0.001
    with pytest.raises(ValueError, match="invalid_simulation_clock"):
        circle(86400)
    with pytest.raises(ValueError, match="invalid_simulation_clock"):
        circle(float("nan"))


def test_lineage_disjoint_and_unique():
    original = sample()
    validate_columns(original, SPEC)
    altered = original.copy()
    altered.loc[0, "split"] = "evaluation"
    with pytest.raises(ValueError, match="run_or_seed_leakage"):
        validate_columns(altered, SPEC)
    altered.loc[0, "run_id"] = "run-different-name"
    with pytest.raises(ValueError, match="run_or_seed_leakage"):
        validate_columns(altered, SPEC)
    with pytest.raises(ValueError, match="duplicate"):
        validate_columns(pd.concat([original, original]), SPEC)


def test_private_outcomes_and_future_fields_are_never_features():
    raw = {
        "trip_id": "synthetic-1",
        "kind": "car",
        "original_s": 2350,
        "flex_minutes": 15,
        "original_route": ["a", "b"],
        "accepted": True,
        "arrival_s": 3000,
        "compliance_draw": True,
    }
    manifest = {"run_id": "s0-1", "network_version": "fixture", "seed": 1}
    a = behavior([raw], manifest, "train", {"a": 10, "b": 20}, WINDOW)
    b = behavior(
        [{**raw, "accepted": False, "arrival_s": 12345}],
        manifest,
        "train",
        {"a": 10, "b": 20},
        WINDOW,
    )
    assert a.equals(b)
    assert a["sample_id"].iat[0] != raw["trip_id"]
    assert "trip_id" not in a and "arrival_s" not in a
    with pytest.raises(ValueError, match="private_or_unregistered_columns"):
        validate_columns(a.assign(names="private"), SPEC)


def test_preprocessor_missing_categories_outliers_and_constant():
    x = sample()
    x["in_planned_peak"] = 0
    x.loc[0, "route_distance_m"] = np.nan
    state = fit_preprocessor(x, SPEC, SETTINGS)
    val = x.copy()
    val["split"] = "evaluation"
    val["run_id"] = "run-9"
    val["seed"] = 9
    val.loc[0, "vehicle_mode"] = "bus"
    val.loc[1, "route_distance_m"] = 5000000
    result, cols, q = transform(val, state)
    assert np.isfinite(result).all()
    assert "in_planned_peak" in state["dropped"]
    assert "route_distance_m__missing" in cols
    assert q["unknown_category_fraction"] == pytest.approx(1 / 12)
    assert q["outlier_fraction"] > 0
    assert sum(result[0, i] for i, c in enumerate(cols) if c.startswith("vehicle_mode=")) == 0
    with pytest.raises(ValueError, match="train_only"):
        fit_preprocessor(val, SPEC, SETTINGS)


def test_categorical_mode_not_ordinal_and_constant_dataset_rejected():
    x = sample()
    state = fit_preprocessor(x, SPEC, SETTINGS)
    arr, cols, _ = transform(x, state)
    first = cols.index("vehicle_mode=car")
    second = cols.index("vehicle_mode=motorcycle")
    assert set(arr[:, first]) == {0, 0.7}
    assert set(arr[:, second]) == {0, 0.7}
    for group in SPEC.values():
        for key in group:
            x[key] = x[key].iloc[0]
    with pytest.raises(ValueError, match="no_nonconstant"):
        fit_preprocessor(x, SPEC, SETTINGS)


def test_ward_kmeans_metrics_permutation_and_singleton():
    x = np.array([[0, 0], [0, 1], [0.2, 0], [10, 10], [10, 11], [11, 11]], dtype=float)
    a = fit(x, 2, "kmeans", 88, SETTINGS)
    b = fit(x, 2, "kmeans", 88, SETTINGS)
    w = fit(x, 2, "ward", 88, SETTINGS)
    assert a["labels"].tolist() == b["labels"].tolist()
    assert w["tree"].shape == (5, 4)
    assert adjusted_rand_score(a["labels"], 1 - a["labels"]) == 1
    assert adjusted_rand_score(a["labels"], w["labels"]) == 1
    assert metrics(x, a["labels"], SETTINGS)["silhouette"] == pytest.approx(
        silhouette_score(x, a["labels"])
    )
    assert metrics(x, np.zeros(6), SETTINGS)["silhouette"] is None
    assert metrics(x, np.array([0, 0, 0, 0, 0, 1]), SETTINGS)["singleton"]
    with pytest.raises(ValueError, match="invalid_k"):
        fit(x, 6, "ward", 88, SETTINGS)
    with pytest.raises(ValueError, match="insufficient_distinct"):
        fit(np.zeros((6, 2)), 3, "ward", 88, SETTINGS)


def test_ward_budget():
    x = np.arange(16).reshape(8, 2)
    with pytest.raises(ValueError, match="ward_budget"):
        fit(x, 2, "ward", 88, {**SETTINGS, "ward_max_rows": 4})


def test_round_trip_portable_parameters():
    x = sample()
    state = fit_preprocessor(x, SPEC, SETTINGS)
    zm, cols, _ = transform(x, state)
    a = fit(zm, 2, "ward", 88, SETTINGS)
    model = {"preprocessing": state, "centers": a["centers"].tolist(), "column_order": cols}
    saved = json.loads(json.dumps(model, sort_keys=True))
    replay = replay_matrix(x, saved)
    assert np.array_equal(zm, replay)
    assert np.array_equal(assign(zm, a["centers"]), assign(replay, saved["centers"]))
    with pytest.raises(ValueError, match="replay_feature_order"):
        replay_matrix(x, {**saved, "column_order": ["wrong"] * len(cols)})


def test_model_registry_rejects_changed_file(tmp_path):
    f = tmp_path / "model.json"
    f.write_text("{}", encoding="utf-8")
    p = tmp_path / "registry.json"
    p.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "allowed_use": "descriptive_research_only",
                "file_sha256": {"model.json": sha256(f)},
            }
        ),
        encoding="utf-8",
    )
    assert verify(tmp_path)["schema_version"] == 1
    f.write_text('{"changed":1}', encoding="utf-8")
    with pytest.raises(ValueError, match="hash_mismatch"):
        verify(tmp_path)


def test_directional_chain_splits_at_branch_and_omits_cycle():
    ids = {"a", "b", "c", "d", "x", "y"}
    outgoing = {"a": ["b"], "b": ["c", "d"], "c": [], "d": [], "x": ["y"], "y": ["x"]}
    paths = list(chains(ids, outgoing))
    assert paths == [["a", "b"], ["c"], ["d"]]


def test_profile_window_and_unknown_capacity():
    edges = pd.DataFrame(
        [
            {
                "begin_s": 1800,
                "end_s": 1860,
                "edge_id": "a",
                "left_veh": 3,
                "entered_veh": 2,
                "vehicle_seconds": 20.0,
                "speed_mps": 10.0,
                "waiting_vehicle_s": 4.0,
            },
            {
                "begin_s": 1800,
                "end_s": 1860,
                "edge_id": "b",
                "left_veh": 4,
                "entered_veh": 9,
                "vehicle_seconds": 20.0,
                "speed_mps": 5.0,
                "waiting_vehicle_s": 2.0,
            },
        ]
    )
    manifest = {"steps": 3000, "run_id": "observed", "seed": 2, "network_version": "v2"}
    registry = [{"entity_id": "j", "edges": ["a", "b"], "entry_edge": "a"}]
    b = measure_panel(edges, registry, manifest, "train", WINDOW, "B")
    c = measure_panel(edges, registry, manifest, "train", WINDOW, "C")
    assert b["flow_count"].tolist() == [7, 0]
    assert c["flow_count"].tolist() == [2, 0]
    assert b.iloc[0]["speed_mps"] == 7.5 and pd.isna(b.iloc[1]["speed_mps"])
    assert b["capacity_veh_h"].isna().all() and b["v_by_c"].isna().all()
    assert profile_features(b, "B", 2)["covered_bins"].iloc[0] == 1
    with pytest.raises(ValueError, match="insufficient"):
        measure_panel(edges, registry, {**manifest, "steps": 2999}, "train", WINDOW, "B")
    with pytest.raises(ValueError, match="duplicate"):
        measure_panel(pd.concat([edges, edges]), registry, manifest, "train", WINDOW, "B")


def test_entity_eligibility_train_only_and_block_bootstrap():
    frame = sample()
    train = frame.assign(covered_bins=1)
    eval_set = frame.assign(split="evaluation", covered_bins=6, run_id="run-2", seed=2)
    merged = pd.concat([train, eval_set], ignore_index=True)
    covered, eligible = retain_covered(merged, 3)
    assert covered.empty and not eligible.any()
    boot = aggregate(frame, "A", [v for vals in SPEC.values() for v in vals], ["run-1", "run-1"])
    assert len(boot) == 24 and boot["sample_id"].is_unique


def test_profile_explanations_derived_from_distribution():
    x = sample()
    groups = np.repeat([0, 1], 6)
    p = profile(x, groups, SPEC, "test-model", "SIMULATED_ON_SYNTHETIC", {})
    assert p[0]["sample_count"] == p[1]["sample_count"] == 6
    first = p[0]["numeric"]["route_distance_m"]["median"]
    assert first == float(x.iloc[:6]["route_distance_m"].median())
    assert all(r["reason"] in ("HIGHER_MEDIAN", "LOWER_MEDIAN") for r in p[0]["reason_codes"])


def test_dashboard_and_citizen_contract_privacy():
    citizen = {
        "schema_version": 1,
        "scope": "demo",
        "recommendation_mode": "planner_preferences_only",
        "status": "INSUFFICIENT_INFORMATION",
        "departure_can_be_kept": True,
        "reason_codes": ["EVALUATION_ONLY"],
        "contains_person_labels": False,
    }
    validate_citizen(citizen)
    with pytest.raises(ValueError, match="disallows_cluster"):
        validate_citizen({**citizen, "cluster_id": 1})
    shape = {
        "type": "FeatureCollection",
        "schema_version": 1,
        "purpose": "descriptive_research_only",
        "features": [
            {
                "properties": {
                    "scope": "junction",
                    "cluster_id": 0,
                    "model_status": "EXPLORATORY",
                    "purpose": "research_only",
                    "data_quality": "SIMULATED_PROVISIONAL",
                }
            }
        ],
    }
    validate_infrastructure(shape)
    shape["features"][0]["properties"]["employment"] = "teacher"
    with pytest.raises(ValueError, match="disallows_noninfra"):
        validate_infrastructure(shape)
