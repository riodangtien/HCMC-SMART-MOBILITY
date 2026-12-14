"""Auditable preprocessing, clustering, internal validation and block robustness."""

import math

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import cut_tree, linkage
from scipy.spatial.distance import cdist
from sklearn.cluster import KMeans
from sklearn.metrics import (
    adjusted_rand_score,
    calinski_harabasz_score,
    davies_bouldin_score,
    silhouette_score,
)

from services.clustering.features import META, validate_columns


def select_features(raw, spec):
    return raw.loc[:, [*META, *(value for group in spec.values() for value in group)]].copy()


def finite_series(values):
    return pd.to_numeric(values, errors="raise").replace([np.inf, -np.inf], np.nan)


def fit_preprocessor(frame, spec, settings, scaling="standard"):
    validate_columns(frame, spec)
    if set(frame["split"]) != {"train"}:
        raise ValueError("preprocessor_fit_requires_train_only")
    fields = {
        "numeric": {},
        "cyclic": {},
        "categories": {},
        "dropped": [],
        "scaling": scaling,
        "categorical_weight": settings["categorical_weight"],
        "cyclic_weight": settings["cyclic_weight"],
        "fit_runs": sorted(frame["run_id"].unique()),
    }
    for name in spec["numeric"]:
        data = finite_series(frame[name])
        q = data.dropna()
        if len(q) < 2 or q.nunique() < 2:
            fields["dropped"].append(name)
            continue
        median = float(q.median())
        fill = data.fillna(median)
        center = float(fill.mean()) if scaling == "standard" else median
        s = (
            float(fill.std(ddof=0))
            if scaling == "standard"
            else float(q.quantile(0.75) - q.quantile(0.25))
        )
        scale = s if math.isfinite(s) and s > 0 else 1.0
        iqr = float(q.quantile(0.75) - q.quantile(0.25))
        fields["numeric"][name] = {
            "fill": median,
            "center": center,
            "scale": scale,
            "iqr": iqr,
            "median": median,
            "missing_indicator": bool(data.isna().any()),
        }
    for name in spec["cyclic"]:
        values = finite_series(frame[name]).dropna()
        if len(values) < 2 or values.nunique() < 2:
            fields["dropped"].append(name)
        else:
            fields["cyclic"][name] = float(values.median())
    for name in spec["categories"]:
        values = sorted(str(x) for x in frame[name].dropna().unique())
        if len(values) < 2:
            fields["dropped"].append(name)
        else:
            fields["categories"][name] = values
    if not any(fields[k] for k in ("numeric", "cyclic", "categories")):
        raise ValueError("no_nonconstant_features")
    return fields


def transform(frame, state):
    arrays = []
    labels = []
    filled = []
    outliers = np.zeros(len(frame), dtype=bool)
    unknown = np.zeros(len(frame), dtype=bool)
    for name, p in state["numeric"].items():
        values = finite_series(frame[name])
        missing = values.isna().to_numpy()
        data = values.fillna(p["fill"]).to_numpy(dtype=float)
        scale = p["scale"]
        arrays.append((data - p["center"]) / scale)
        labels.append(name)
        filled.append(missing)
        if p["iqr"] > 0:
            outliers |= (np.abs(data - p["median"]) > 3 * p["iqr"]) & ~missing
        if p["missing_indicator"]:
            arrays.append(missing.astype(float) * 0.5)
            labels.append(name + "__missing")
    for name, p in state["cyclic"].items():
        values = finite_series(frame[name])
        filled.append(values.isna().to_numpy())
        arrays.append(values.fillna(p).to_numpy(dtype=float) * state["cyclic_weight"])
        labels.append(name)
    for name, categories in state["categories"].items():
        values = frame[name].astype("string")
        bad = ~values.isin(categories)
        unknown |= bad.to_numpy()
        filled.append(values.isna().to_numpy())
        for value in categories:
            arrays.append(
                values.eq(value).fillna(False).to_numpy(dtype=float) * state["categorical_weight"]
            )
            labels.append(f"{name}={value}")
    matrix = np.column_stack(arrays)
    if not np.isfinite(matrix).all():
        raise ValueError("nonfinite_transformed_features")
    counts = np.column_stack(filled).sum(axis=1)
    return (
        matrix,
        labels,
        {
            "outlier_fraction": float(outliers.mean()),
            "missing_fraction": float(np.mean(filled)),
            "unknown_category_fraction": float(unknown.mean()),
            "row_missing": counts.tolist(),
        },
    )


def legal_k(x, k, max_rows):
    if not isinstance(k, int) or not 2 <= k < len(x) or len(x) > max_rows:
        raise ValueError("invalid_k_or_ward_budget")
    if len(np.unique(x, axis=0)) < k:
        raise ValueError("insufficient_distinct_feature_vectors")


def fit(x, k, algorithm, seed, settings):
    legal_k(x, k, settings["ward_max_rows"] if algorithm == "ward" else len(x))
    tree = None
    if algorithm == "kmeans":
        model = KMeans(
            n_clusters=k, random_state=seed, n_init=12, init="k-means++", algorithm="lloyd"
        )
        labels = model.fit_predict(x)
        centers = model.cluster_centers_
    elif algorithm == "ward":
        tree = linkage(x, method="ward", metric="euclidean")
        labels = cut_tree(tree, n_clusters=k).reshape(-1)
        centers = np.array([x[labels == i].mean(axis=0) for i in range(k)])
    else:
        raise ValueError("unsupported_algorithm")
    if len(set(labels)) != k:
        raise ValueError("collapsed_cluster")
    return {"labels": labels, "centers": centers, "tree": tree}


def assign(x, centers):
    return cdist(x, centers, metric="sqeuclidean").argmin(axis=1)


def metrics(x, y, settings):
    distinct, counts = np.unique(y, return_counts=True)
    n = len(y)
    stats = {
        "n": n,
        "k_observed": len(distinct),
        "cluster_sizes": {str(i): int(v) for i, v in zip(distinct, counts, strict=True)},
        "silhouette": None,
        "davies_bouldin": None,
        "calinski_harabasz": None,
        "wcss": None,
        "singleton": bool(counts.min() == 1) if n else False,
        "min_size": int(counts.min()) if n else 0,
        "max_share": float(counts.max() / n) if n else None,
    }
    if 1 < len(distinct) < n:
        cap = settings["silhouette_max_rows"]
        stats["silhouette"] = float(
            silhouette_score(
                x, y, sample_size=cap if n > cap else None, random_state=settings["seed"]
            )
        )
        stats["davies_bouldin"] = float(davies_bouldin_score(x, y))
        stats["calinski_harabasz"] = float(calinski_harabasz_score(x, y))
        stats["wcss"] = float(
            sum(((x[y == label] - x[y == label].mean(axis=0)) ** 2).sum() for label in distinct)
        )
    return stats


def aggregate(raw, model, columns, boot_runs=None):
    if boot_runs is not None:
        parts = []
        for i, run in enumerate(boot_runs):
            block = raw.loc[raw["run_id"].eq(run)].copy()
            block["sample_id"] += f"/bootstrap-{i}"
            parts.append(block)
        raw = pd.concat(parts, ignore_index=True)
    if model == "A":
        return raw.loc[:, [*META, *columns]].copy().reset_index(drop=True)
    # One junction or direction per split. Run means receive equal weight.
    group = raw.groupby("entity_id", sort=True)
    body = group[columns].mean()
    body["entity_id"] = body.index
    body["sample_id"] = body.index
    body["run_id"] = "block-summary-" + str(raw["split"].iloc[0])
    body["seed"] = int(raw["seed"].min())
    body[["split", "network_version", "quality"]] = (
        raw[["split", "network_version", "quality"]].iloc[0].to_list()
    )
    return body.reset_index(drop=True).loc[:, [*META, *columns]]


def scan(x, val, settings):
    scores = []
    models = {}
    for algorithm in ("kmeans", "ward"):
        proposals = []
        for k in range(settings["k_min"], min(settings["k_max"], len(x) - 1) + 1):
            try:
                result = fit(x, k, algorithm, settings["seed"], settings)
            except ValueError as exc:
                scores.append({"algorithm": algorithm, "k": k, "valid": False, "reason": str(exc)})
                continue
            train = metrics(x, result["labels"], settings)
            vl = assign(val, result["centers"])
            valid = metrics(val, vl, settings)
            ok = (
                train["min_size"]
                >= max(
                    settings["min_cluster_size"],
                    math.ceil(settings["min_cluster_fraction"] * len(x)),
                )
                and valid["k_observed"] == k
                and valid["min_size"] >= settings["min_cluster_size"]
            )
            row = {
                "algorithm": algorithm,
                "k": k,
                "valid": ok,
                "reason": None if ok else "min_size_or_validation_collapse",
                **{f"train_{name}": value for name, value in train.items()},
                **{f"validation_{name}": value for name, value in valid.items()},
            }
            scores.append(row)
            if ok:
                proposals.append(row)
                models[algorithm, k] = result
        ranks = pd.DataFrame(proposals)
        if not ranks.empty:
            combined = (
                ranks["validation_silhouette"].rank(ascending=False, method="min")
                + ranks["validation_davies_bouldin"].rank(ascending=True, method="min")
                + ranks["validation_calinski_harabasz"].rank(ascending=False, method="min")
            )
            for row, rank_sum in zip(proposals, combined, strict=True):
                row["rank_sum"] = float(rank_sum)
    return scores, models


def profile(assigned, y, features, model_id, quality, stability):
    output = []
    for label in sorted(set(y)):
        group = assigned.loc[y == label]
        summary = {}
        for name in features["numeric"] + features["cyclic"]:
            values = finite_series(group[name]).dropna()
            if len(values):
                summary[name] = {
                    "mean": float(values.mean()),
                    "median": float(values.median()),
                    "iqr": float(values.quantile(0.75) - values.quantile(0.25)),
                    "observed": len(values),
                }
        cat = {
            name: {str(k): int(v) for k, v in group[name].value_counts().items()}
            for name in features["categories"]
        }
        signals = []
        for name, item in summary.items():
            whole = finite_series(assigned[name]).dropna()
            scale = whole.quantile(0.75) - whole.quantile(0.25)
            if scale > 0:
                delta = float((item["median"] - whole.median()) / scale)
                signals.append(
                    (abs(delta), name, "HIGHER_MEDIAN" if delta > 0 else "LOWER_MEDIAN", delta)
                )
        reasons = [
            {"feature": name, "reason": reason, "scaled_median_delta": delta}
            for _, name, reason, delta in sorted(signals, reverse=True)[:3]
            if delta
        ]
        output.append(
            {
                "cluster_id": int(label),
                "model_id": model_id,
                "sample_count": len(group),
                "data_quality": quality,
                "numeric": summary,
                "categorical_counts": cat,
                "reason_codes": reasons,
                "stability": stability,
                "interpretation": "median differences in the assignment cohort",
                "limitations": (
                    "descriptive only; not a person profile, eligibility rule or forecast"
                ),
            }
        )
    return output


def robustness(
    raw_train, val, train, base_x, state, base_labels, algorithm, k, spec, model, settings
):
    """Expose stability of the validation assignments under predefined perturbations."""
    results = []
    anchor = transform(val, state)[0]
    runs = sorted(raw_train["run_id"].unique())

    def measure(label, x, z, trial_seed, clusters=k):
        try:
            new = fit(x, clusters, algorithm, trial_seed, settings)
            y = assign(z, new["centers"])
            value = float(adjusted_rand_score(base_labels, y))
            status = "OK" if len(set(y)) >= 2 else "validation_collapsed"
            results.append(
                {
                    "test": label,
                    "seed": trial_seed,
                    "k": clusters,
                    "ari": value if status == "OK" else None,
                    "status": status,
                }
            )
        except ValueError as exc:
            results.append(
                {"test": label, "seed": trial_seed, "k": clusters, "ari": None, "status": str(exc)}
            )

    columns = [c for group in spec.values() for c in group]
    for seed in settings["stability_seeds"]:
        rng = np.random.default_rng(seed)
        measure("initialization", base_x, anchor, seed)
        sample = rng.choice(runs, size=len(runs), replace=True)
        train_block = aggregate(raw_train, model, columns, boot_runs=sample.tolist())
        try:
            local = fit_preprocessor(train_block, spec, settings)
            measure(
                "whole_run_bootstrap",
                transform(train_block, local)[0],
                transform(val, local)[0],
                seed,
            )
            results[-1]["sampled_training_runs"] = list(sample)
        except ValueError as exc:
            results.append(
                {
                    "test": "whole_run_bootstrap",
                    "seed": seed,
                    "k": k,
                    "ari": None,
                    "status": str(exc),
                    "sampled_training_runs": list(sample),
                }
            )
        measure(
            "feature_noise",
            base_x + rng.normal(0, settings["perturbation_sd"], base_x.shape),
            anchor,
            seed,
        )
    altered = fit_preprocessor(train, spec, settings, "robust")
    measure(
        "robust_scaler", transform(train, altered)[0], transform(val, altered)[0], settings["seed"]
    )
    drop = next(iter(spec["numeric"]))
    reduced = {group: tuple(x for x in names if x != drop) for group, names in spec.items()}
    try:
        tr = select_features(train, reduced)
        vl = select_features(val, reduced)
        minus = fit_preprocessor(tr, reduced, settings)
        measure("drop_" + drop, transform(tr, minus)[0], transform(vl, minus)[0], settings["seed"])
    except ValueError as exc:
        results.append(
            {
                "test": "drop_" + drop,
                "seed": settings["seed"],
                "k": k,
                "ari": None,
                "status": str(exc),
            }
        )
    for other in (k - 1, k + 1):
        if settings["k_min"] <= other <= settings["k_max"]:
            measure("k_sensitivity", base_x, anchor, settings["seed"], other)
    return results
