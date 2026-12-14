"""Fit registered comparisons and export portable, descriptive-only cluster artifacts."""

import argparse
import hashlib
import json
import platform
import threading
import time
from pathlib import Path

import numpy as np
import pandas as pd
import psutil
import scipy
import sklearn
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits

from scripts.build_phase03e3 import PLAN
from scripts.prepare_network import sha256
from scripts.run_phase03e2 import load
from scripts.run_smoke import write_json
from services.clustering.features import validate_columns
from services.clustering.model import (
    aggregate,
    assign,
    fit,
    fit_preprocessor,
    metrics,
    profile,
    robustness,
    scan,
    select_features,
    transform,
)


def write_csv(path, rows):
    pd.DataFrame(rows).to_csv(path, index=False)


def read_dataset(folder, name, variant):
    manifest = load(folder / f"{name}-dataset.json")
    data = folder / manifest["features_file"]
    if sha256(data) != manifest["features_sha256"]:
        raise ValueError("dataset_hash_mismatch")
    spec = {k: tuple(v) for k, v in manifest["feature_variants"][variant].items()}
    raw = select_features(pd.read_csv(data, dtype={"entity_id": str, "sample_id": str}), spec)
    validate_columns(raw, spec)
    runs = {r["run_id"]: r for r in manifest["source_runs"]}
    ledger = raw[["run_id", "seed", "split"]].drop_duplicates()
    for split, group in load(PLAN)["splits"].items():
        actual = ledger.loc[ledger["split"].eq(split)]
        if sorted(actual["seed"]) != sorted(group["seeds"]) or any(
            runs.get(row.run_id, {}).get("source_stage") != group["stage"]
            or runs[row.run_id]["seed"] != int(row.seed)
            for row in actual.itertuples(index=False)
        ):
            raise ValueError("unexpected_lineage")
    return raw, spec, manifest


def verify(out):
    registry = load(out / "registry.json")
    if registry.get("schema_version") != 1:
        raise ValueError("unsupported_cluster_registry_version")
    if registry.get("allowed_use") != "descriptive_research_only":
        raise ValueError("invalid_model_use")
    for name, checksum in registry["file_sha256"].items():
        p = (out / name).resolve()
        if not p.is_relative_to(out.resolve()) or not p.is_file() or sha256(p) != checksum:
            raise ValueError(f"cluster_artifact_hash_mismatch:{name}")
    return registry


def replay_labels(out, data):
    registry = verify(out)
    model = load(out / "model.json")
    raw, spec, desc = read_dataset(data, registry["family"], registry["feature_variant"])
    if registry["dataset_sha256"] != desc["features_sha256"]:
        raise ValueError("replay_dataset_mismatch")
    evaluation = aggregate(
        raw.loc[raw["split"].eq("evaluation")],
        registry["family"],
        [c for group in spec.values() for c in group],
    )
    x = replay_matrix(evaluation, model)
    predicted = assign(x, np.asarray(model["centers"]))
    baseline = pd.read_csv(out / "evaluation-assignments.csv", dtype={"sample_id": str})
    if (
        evaluation["sample_id"].tolist() != baseline["sample_id"].tolist()
        or predicted.tolist() != baseline["cluster_id"].tolist()
    ):
        raise ValueError("nonreproducible_assignments")
    return {
        "status": "PASS",
        "mode": "RECORDED_ARTIFACT_REPLAY",
        "model_id": registry["model_id"],
        "n": len(predicted),
        "training_dataset_sha256": registry["training_matrix_sha256"],
    }


def replay_matrix(evaluation, model):
    x, names, _ = transform(evaluation, model["preprocessing"])
    order = model["column_order"]
    if len(names) != len(order) or len(set(order)) != len(order) or set(names) != set(order):
        raise ValueError("replay_feature_order_mismatch")
    permutation = {name: index for index, name in enumerate(names)}
    return x[:, [permutation[name] for name in order]]


def fit_one(
    folder, out, name, variant, protocol, manual_algo=None, manual_k=None, manual_seed=None
):
    raw, spec, manifest = read_dataset(folder, name, variant)
    settings = {**protocol["fit"]}
    if manual_k is not None and not settings["k_min"] <= manual_k <= settings["k_max"]:
        raise ValueError("k_outside_registered_range")
    if manual_seed is not None:
        if not 0 <= manual_seed <= 2**32 - 1:
            raise ValueError("invalid_random_seed")
        settings["seed"] = manual_seed
    columns = [c for group in spec.values() for c in group]
    blocks = {
        s: aggregate(raw.loc[raw["split"].eq(s)], name, columns)
        for s in ("train", "validation", "evaluation")
    }
    if min(map(len, blocks.values())) < settings["min_entities"]:
        raise ValueError("insufficient_profile_entities")
    train, val, test = (blocks[s] for s in ("train", "validation", "evaluation"))
    processor = fit_preprocessor(train, spec, settings)
    plain = transform(train, processor)
    validation = transform(val, processor)
    evaluation = transform(test, processor)
    x, cols, train_quality = plain
    z, _, val_quality = validation
    v, _, test_quality = evaluation
    p = psutil.Process()
    timings = {"peak_sampled_python_rss_bytes": p.memory_info().rss}
    stop = threading.Event()

    def sample():
        while not stop.wait(0.025):
            timings["peak_sampled_python_rss_bytes"] = max(
                timings["peak_sampled_python_rss_bytes"], p.memory_info().rss
            )

    thread = threading.Thread(target=sample, daemon=True)
    tick = time.perf_counter()
    thread.start()
    try:
        with threadpool_limits(limits=2):
            grid, models = scan(x, z, settings)
            winners = {}
            for algo in ("kmeans", "ward"):
                finalists = [r for r in grid if r["algorithm"] == algo and r["valid"]]
                if finalists:
                    winners[algo] = min(finalists, key=lambda r: (r["rank_sum"], r["k"]))
            preferred = manual_algo or ("ward" if name == "C" else "kmeans")
            if preferred not in winners and manual_k is None:
                raise ValueError(f"no_candidate_passed_validation_size_gate:{name}:{preferred}")
            k = manual_k if manual_k is not None else winners[preferred]["k"]
            fitted = models.get((preferred, k))
            if fitted is None:
                fitted = fit(x, k, preferred, settings["seed"], settings)
            validation_y = assign(z, fitted["centers"])
            t = time.perf_counter()
            eval_y = assign(v, fitted["centers"])
            timings["eval_assignment_ms"] = (time.perf_counter() - t) * 1000
            robust = robustness(
                raw.loc[raw["split"].eq("train")],
                val,
                train,
                x,
                processor,
                validation_y,
                preferred,
                k,
                spec,
                name,
                settings,
            )
            pca = PCA(n_components=2, svd_solver="full").fit(x)
            scores = pca.transform(v)
            eval_stats = metrics(v, eval_y, settings)
            counterpart = "ward" if preferred == "kmeans" else "kmeans"
            other = models.get((counterpart, k))
            if other is None:
                other = fit(x, k, counterpart, settings["seed"], settings)
            alt = assign(v, other["centers"])
            alt_stats = metrics(v, alt, settings)
            ward = fitted if preferred == "ward" else other
    finally:
        stop.set()
        thread.join()
    timings["fit_and_stability_wall_s"] = time.perf_counter() - tick
    out.mkdir(parents=True)
    matrix_hash = hashlib.sha256(x.astype("<f8").tobytes(order="C")).hexdigest()
    model_id = f"{name}-{variant}-{preferred}-k{k}-s{settings['seed']}-{matrix_hash[:12]}"
    boots = [
        d["ari"] for d in robust if d["test"] == "whole_run_bootstrap" and d["ari"] is not None
    ]
    stability_report = {
        "bootstrap_median_ari": float(np.median(boots)) if boots else None,
        "valid_bootstraps": len(boots),
        "bootstrap_distinct_runs_cap": len(set(raw.loc[raw["split"].eq("train"), "run_id"])),
        "anchor": "validation profiles, preprocessing refit on sampled training run blocks",
    }
    cluster_summary = profile(
        test, eval_y, spec, model_id, manifest["classification"], stability_report
    )
    for item in cluster_summary:
        positions = np.flatnonzero(eval_y == item["cluster_id"])
        if len(positions):
            nearest = assign(fitted["centers"][[item["cluster_id"]]], v[positions])[0]
            item["representative_sample_id"] = str(test.iloc[positions[nearest]]["sample_id"])
    write_json(out / "cluster-profiles.json", cluster_summary)
    write_csv(out / "k-grid.csv", grid)
    write_csv(out / "stability.csv", robust)
    provenance = []
    for run_id, group in raw.loc[raw["split"].eq("evaluation")].groupby("run_id"):
        single = aggregate(group, name, columns)
        coordinates = transform(single, processor)[0]
        tags = assign(coordinates, fitted["centers"])
        for sample, label in zip(single["sample_id"], tags, strict=True):
            provenance.append({"run_id": run_id, "sample_id": sample, "cluster_id": int(label)})
    write_csv(out / "evaluation-by-run.csv", provenance)
    projection = test[["sample_id", "entity_id", "quality"]].assign(
        cluster_id=eval_y,
        paired_algorithm_cluster=alt,
        pc1=scores[:, 0],
        pc2=scores[:, 1],
        missing_features=test_quality["row_missing"],
    )
    projection.to_csv(out / "evaluation-assignments.csv", index=False)
    write_json(
        out / "model.json",
        {
            "schema_version": 1,
            "algorithm": preferred,
            "k": k,
            "seed": settings["seed"],
            "preprocessing": processor,
            "centers": fitted["centers"].tolist(),
            "column_order": cols,
            "pca": {
                "explained_variance_ratio": pca.explained_variance_ratio_.tolist(),
                "components": pca.components_.tolist(),
                "mean": pca.mean_.tolist(),
            },
            "ward_assignment": "nearest_training_centroid" if preferred == "ward" else None,
        },
    )
    np.save(out / "ward-linkage.npy", ward["tree"], allow_pickle=False)
    software = {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "scipy": scipy.__version__,
        "scikit-learn": sklearn.__version__,
    }
    write_json(
        out / "metrics.json",
        {
            "train": metrics(x, fitted["labels"], settings),
            "validation": metrics(z, validation_y, settings),
            "evaluation": eval_stats,
            "paired_algorithm": counterpart,
            "paired_evaluation_metrics": alt_stats,
            "same_k_evaluation_ari": float(adjusted_rand_score(eval_y, alt))
            if len(set(eval_y)) > 1 and len(set(alt)) > 1
            else None,
            "k_winners": winners,
            "stability_summary": stability_report,
            "input_quality": {
                "train": train_quality,
                "validation": val_quality,
                "evaluation": test_quality,
            },
        },
    )
    registry = {
        "schema_version": 1,
        "model_id": model_id,
        "family": name,
        "feature_variant": variant,
        "allowed_use": "descriptive_research_only",
        "network_version": manifest["network_version"],
        "data_quality": manifest["classification"],
        "dataset_id": manifest["dataset_id"],
        "dataset_sha256": manifest["features_sha256"],
        "training_matrix_sha256": matrix_hash,
        "source_training_runs": sorted(raw.loc[raw["split"].eq("train"), "run_id"].unique()),
        "software": software,
        "seed": settings["seed"],
        "algorithm": preferred,
        "k": k,
        "selected": winners,
        "hyperparameters": {
            "n_init": 12 if preferred == "kmeans" else None,
            "linkage": "ward" if preferred == "ward" else None,
            "metric": "euclidean",
            "seed": settings["seed"],
        },
        "feature_schema": spec,
        "plan_sha256": sha256(PLAN),
        "purpose": "manual_exploration"
        if manual_algo or manual_k or manual_seed is not None
        else "registered_evaluation",
        "file_sha256": {p.name: sha256(p) for p in sorted(out.iterdir())},
        "software_scope": "local CPU, no serving and no priority decisions",
    }
    timings["artifact_bytes"] = sum(p.stat().st_size for p in out.iterdir())
    write_json(out / "registry.json", registry)
    write_json(out / "benchmark.json", timings)
    verify(out)
    print(
        json.dumps(
            {
                "model_id": model_id,
                "counts": {s: len(b) for s, b in blocks.items()},
                "k": k,
                "eval_silhouette": eval_stats["silhouette"],
            }
        ),
        flush=True,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    run = sub.add_parser("fit")
    run.add_argument("dataset", type=Path)
    run.add_argument("output", type=Path)
    run.add_argument("--model", choices=("A", "B", "C", "all"), default="all")
    run.add_argument("--variant", choices=("shape", "magnitude"), default="shape")
    run.add_argument("--algorithm", choices=("ward", "kmeans"))
    run.add_argument("--k", type=int)
    run.add_argument("--seed", type=int)
    replay = sub.add_parser("replay")
    replay.add_argument("dataset", type=Path)
    replay.add_argument("model", type=Path)
    compare = sub.add_parser("compare")
    compare.add_argument("model", type=Path)
    a = p.parse_args()
    if a.command == "replay":
        print(json.dumps(replay_labels(a.model, a.dataset)))
    elif a.command == "compare":
        print(
            json.dumps(
                {
                    "mode": "RECORDED_ARTIFACT_REPLAY",
                    "registry": verify(a.model),
                    "metrics": load(a.model / "metrics.json"),
                    "profiles": load(a.model / "cluster-profiles.json"),
                },
                ensure_ascii=False,
            )
        )
    else:
        protocol = load(PLAN)
        if a.model == "all":
            for model, variant in (
                ("A", "shape"),
                ("B", "shape"),
                ("C", "shape"),
                ("C", "magnitude"),
            ):
                fit_one(
                    a.dataset,
                    a.output / f"{model}-{variant}",
                    model,
                    variant,
                    protocol,
                    a.algorithm,
                    a.k,
                    a.seed,
                )
        else:
            fit_one(a.dataset, a.output, a.model, a.variant, protocol, a.algorithm, a.k, a.seed)


if __name__ == "__main__":
    main()
