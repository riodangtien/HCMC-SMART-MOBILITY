"""Generate plots and aggregate interface examples from verified cluster artifacts."""

import argparse
import time
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import dendrogram
from sklearn.metrics import adjusted_rand_score

matplotlib.use("Agg")
from matplotlib import pyplot as plt  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402

from scripts.build_phase03e3 import BUNDLE
from scripts.prepare_network import sha256
from scripts.run_phase03e2 import load
from scripts.run_phase03e3 import read_dataset, replay_matrix, verify
from scripts.run_smoke import write_json
from services.clustering.contracts import validate_citizen, validate_infrastructure
from services.clustering.features import make_network
from services.clustering.model import aggregate


def save(fig, folder, filename, provenance, which):
    fig.savefig(folder / filename, dpi=150)
    plt.close(fig)
    provenance[filename] = which


def figures(dataset, models, dest):
    dest.mkdir(parents=True, exist_ok=False)
    start = time.perf_counter()
    provenance = {}
    entries = {}
    for folder in sorted(models.iterdir()):
        if not (folder / "registry.json").is_file():
            continue
        registry = verify(folder)
        identifier = registry["model_id"]
        name = folder.name
        assignment = pd.read_csv(
            folder / "evaluation-assignments.csv", dtype={"entity_id": str, "sample_id": str}
        )
        metrics = load(folder / "metrics.json")
        profiles = load(folder / "cluster-profiles.json")
        entries[name] = (registry, assignment, profiles, metrics)
        caption = {
            "dataset_id": registry["dataset_id"],
            "model_id": identifier,
            "network_version": registry["network_version"],
            "random_seed": registry["seed"],
            "sample_count": len(assignment),
            "training_count": metrics["train"]["n"],
            "feature_set": registry["feature_schema"],
            "data_class": registry["data_quality"],
            "source_model_sha256": sha256(folder / "model.json"),
            "source_dataset_sha256": registry["dataset_sha256"],
        }
        fig, ax = plt.subplots(2, 2, figsize=(10, 7), layout="constrained")
        grid = pd.read_csv(folder / "k-grid.csv")
        for algorithm, s in grid.groupby("algorithm"):
            for a, field in zip(
                ax.flat,
                (
                    "train_wcss",
                    "validation_silhouette",
                    "validation_davies_bouldin",
                    "validation_calinski_harabasz",
                ),
                strict=True,
            ):
                a.plot(s["k"], s[field], marker="o", label=algorithm)
                rejected = s.loc[~s["valid"]]
                a.scatter(rejected["k"], rejected[field], marker="x", color="#444444", alpha=0.55)
                a.set(xlabel="k", title=field.replace("_", " ").capitalize())
                a.grid(alpha=0.2)
        ax[0, 0].legend()
        fig.suptitle(identifier + " · k scan, crosses fail size/collapse gate")
        save(fig, dest, f"{name}-k-selection.png", provenance, caption)
        fig, ax = plt.subplots(2, 2, figsize=(11, 8), layout="constrained")
        color = plt.get_cmap("tab10")
        for label, g in assignment.groupby("cluster_id"):
            ax[0, 0].scatter(
                g["pc1"], g["pc2"], s=15, alpha=0.55, color=color(label % 10), label=f"C{label}"
            )
        ax[0, 0].legend(fontsize=7, ncol=2)
        ax[0, 0].set(title="PCA projection fit on training", xlabel="PC1", ylabel="PC2")
        sizes = assignment["cluster_id"].value_counts().sort_index()
        ax[0, 1].bar(
            [str(i) for i in sizes.index], sizes.values, color=[color(i % 10) for i in sizes.index]
        )
        ax[0, 1].set(title="Evaluation cluster sizes", xlabel="Cluster", ylabel="Samples")
        descriptions = pd.DataFrame(
            {p["cluster_id"]: {k: v["median"] for k, v in p["numeric"].items()} for p in profiles}
        ).T
        if not descriptions.empty:
            scaled = (descriptions - descriptions.min()) / (
                descriptions.max() - descriptions.min()
            ).replace(0, 1)
            im = ax[1, 0].imshow(scaled.to_numpy(), aspect="auto", cmap="viridis", vmin=0, vmax=1)
            ax[1, 0].set_xticks(
                range(len(descriptions.columns)),
                descriptions.columns,
                rotation=65,
                ha="right",
                fontsize=6,
            )
            ax[1, 0].set_yticks(range(len(descriptions.index)), descriptions.index)
            fig.colorbar(im, ax=ax[1, 0], fraction=0.043, pad=0.03)
        ax[1, 0].set_title("Feature median profiles · within-feature scale")
        data = pd.read_csv(folder / "stability.csv")
        matrix = data.pivot_table(index="test", columns="seed", values="ari", aggfunc="mean")
        mask = np.ma.masked_invalid(matrix.to_numpy())
        im = ax[1, 1].imshow(mask, aspect="auto", cmap="RdYlGn", vmin=-1, vmax=1)
        ax[1, 1].set_xticks(
            range(len(matrix.columns)), [str(v) for v in matrix.columns], rotation=45
        )
        ax[1, 1].set_yticks(range(len(matrix.index)), matrix.index, fontsize=7)
        ax[1, 1].set_title("ARI versus registered validation labels")
        fig.colorbar(im, ax=ax[1, 1], fraction=0.043, pad=0.03)
        fig.suptitle(identifier + f" · evaluation n={len(assignment)}")
        save(fig, dest, f"{name}-profiles-pca-stability.png", provenance, caption)
        fig, ax = plt.subplots(figsize=(9, 4.5), layout="constrained")
        tree = np.load(folder / "ward-linkage.npy", allow_pickle=False)
        dendrogram(tree, truncate_mode="lastp", p=min(24, len(tree)), show_contracted=True, ax=ax)
        ax.set(
            title=f"{name} · Ward training hierarchy (truncated)",
            xlabel="Branches (leaf counts if contracted)",
            ylabel="Euclidean merge distance",
        )
        save(fig, dest, f"{name}-ward-dendrogram.png", provenance, caption)
        missing = load(dataset / f"{registry['family']}-dataset.json")["missing_counts"]
        names = list(missing)
        fig, ax = plt.subplots(figsize=(8, max(3, 0.24 * len(names))), layout="constrained")
        ax.barh(names, [missing[n] for n in names], color="#547f91")
        ax.set(
            title=f"{registry['dataset_id']} · null values across source splits",
            xlabel="Missing feature rows",
        )
        save(fig, dest, f"{name}-missingness.png", provenance, caption)

    geojson(dataset, entries, dest, provenance)
    curves(dataset, entries, dest, provenance)
    interface_catalog(dataset, models, entries, dest)
    if "C-shape" in entries and "C-magnitude" in entries:
        shape = entries["C-shape"][1].set_index("entity_id")
        magnitude = entries["C-magnitude"][1].set_index("entity_id").reindex(shape.index)
        write_json(
            dest / "C-shape-vs-magnitude.json",
            {
                "n": len(shape),
                "adjusted_rand_index": float(
                    adjusted_rand_score(shape["cluster_id"], magnitude["cluster_id"])
                ),
                "common_entities": True,
                "cluster_profiles": "separate experiments; no combined population",
            },
        )
    privacy = {
        "schema_version": 1,
        "scope": "synthetic product contract example",
        "recommendation_mode": "planner_preferences_only",
        "status": "INSUFFICIENT_INFORMATION",
        "departure_can_be_kept": True,
        "reason_codes": ["EVALUATION_ONLY"],
        "contains_person_labels": False,
    }
    validate_citizen(privacy)
    write_json(dest / "citizen-preference-contract-example.json", privacy)
    write_json(dest / "figure-provenance.json", provenance)
    write_json(
        dest / "visualization-benchmark.json",
        {"figures": len(provenance), "wall_s": time.perf_counter() - start},
    )


def support(dataset, family, assignment):
    table = pd.read_csv(dataset / f"{family}-features.csv", dtype={"entity_id": str})
    values = table.loc[table["split"].eq("evaluation")].groupby("entity_id")["covered_bins"].mean()
    matched = assignment.set_index("entity_id")
    return {
        idx: (int(row["cluster_id"]), float(values.loc[idx])) for idx, row in matched.iterrows()
    }


def interface_catalog(dataset, models, entries, dest):
    analytics = []
    infrastructure = []
    for name, (registry, assignment, _, _) in entries.items():
        family = registry["family"]
        manifest = dataset / f"{family}-dataset.json"
        model_folder = models / name
        info = {
            key: registry[key]
            for key in (
                "model_id",
                "dataset_id",
                "network_version",
                "feature_schema",
                "feature_variant",
                "algorithm",
                "k",
                "seed",
                "data_quality",
            )
        }
        info.update(
            source_manifest=f"../datasets/{manifest.name}",
            source_manifest_sha256=sha256(manifest),
            artifacts={
                file: f"../models/{name}/{file}"
                for file in (
                    "registry.json",
                    "k-grid.csv",
                    "cluster-profiles.json",
                    "metrics.json",
                    "stability.csv",
                )
            },
        )
        analytics.append(info)
        if family == "A" or registry["feature_variant"] != "shape":
            continue
        model = load(model_folder / "model.json")
        raw, spec, _ = read_dataset(dataset, family, "shape")
        evaluation = aggregate(
            raw.loc[raw["split"].eq("evaluation")],
            family,
            [feature for fields in spec.values() for feature in fields],
        )
        points = replay_matrix(evaluation, model)
        labels = assignment["cluster_id"].to_numpy()
        centers = np.asarray(model["centers"])[labels]
        distance = np.linalg.norm(points - centers, axis=1)
        inf = assignment[["entity_id", "cluster_id"]].assign(distance=distance)
        eligible = [
            key
            for key, (_, coverage) in support(dataset, family, assignment).items()
            if coverage >= 3
        ]
        representatives = (
            inf.loc[inf["entity_id"].isin(eligible)]
            .sort_values(["distance", "entity_id"])
            .drop_duplicates("cluster_id")
            .sort_values("cluster_id")[["entity_id", "cluster_id"]]
            .to_dict("records")
        )
        infrastructure.append(
            {
                **info,
                "scope": "junction" if family == "B" else "corridor_direction",
                "traffic_panel": f"../datasets/{family}-long-panel.csv",
                "panel_units": {
                    "bin_s": "simulation_seconds",
                    "flow_count": "vehicles_per_bin",
                    "speed_mps": "metres_per_second",
                },
                "representatives": representatives,
            }
        )
    write_json(
        dest / "interface-catalog.json",
        {
            "schema_version": 1,
            "purpose": "descriptive_research_only",
            "research_analytics": analytics,
            "dashboard": {
                "layer": "dashboard-cluster-layers.geojson",
                "filters": ["scope", "cluster_id", "model_status", "network_version"],
                "series": infrastructure,
            },
        },
    )


def geojson(dataset, entries, dest, provenance):
    net = make_network(BUNDLE / "network.net.xml")
    features = []
    fig, axes = plt.subplots(1, 2, figsize=(12, 6), layout="constrained")
    roads = [e.getShape() for e in net.getEdges() if e.allows("passenger")]
    palette = plt.get_cmap("tab10")
    for a, family, key in zip(axes, ("B", "C"), ("B-shape", "C-shape"), strict=True):
        registry, assignment, _, _ = entries[key]
        by_id = support(dataset, family, assignment)
        registry_rows = load(
            dataset / ("B-junction-registry.json" if family == "B" else "C-corridor-registry.json")
        )
        a.add_collection(LineCollection(roads, colors="#dce2e6", linewidths=0.38, zorder=1))
        for item in registry_rows:
            key = item["entity_id"]
            label, coverage = by_id.get(key, (None, None))
            if coverage is not None and coverage < 3:
                label = None
            if family == "B":
                point = [item["x_m"], item["y_m"]]
                xy = list(net.convertXY2LonLat(*point))
                geometry = {"type": "Point", "coordinates": xy}
                a.scatter(
                    *point,
                    s=22 if label is not None else 7,
                    color=palette(label % 10) if label is not None else "#a7b3bc",
                    zorder=3,
                )
                properties = {
                    "scope": "junction",
                    "entity_id": key,
                    "tls_id": item["tls_id"],
                    "capacity_veh_h": None,
                }
            else:
                geometry = {
                    "type": "LineString",
                    "coordinates": [list(net.convertXY2LonLat(*xy)) for xy in item["shape_xy"]],
                }
                if label is not None:
                    xy = np.asarray(item["shape_xy"])
                    a.plot(xy[:, 0], xy[:, 1], color=palette(label % 10), linewidth=1.4, alpha=0.75)
                properties = {
                    "scope": "corridor_direction",
                    "entity_id": key,
                    "road_name": item["name"],
                    "layer": item["layer"],
                    "reverse_entity_id": item["reverse_entity_id"],
                }
            properties.update(
                cluster_id=label,
                covered_bins_mean=coverage,
                model_id=registry["model_id"],
                model_status=(
                    "EXPLORATORY"
                    if label is not None
                    else "INSUFFICIENT_TRAIN_COVERAGE"
                    if coverage is None
                    else "INSUFFICIENT_EVALUATION_COVERAGE"
                ),
                dataset_id=registry["dataset_id"],
                network_version=registry["network_version"],
                data_quality="SIMULATED_PROVISIONAL",
                purpose="research_only",
            )
            features.append({"type": "Feature", "geometry": geometry, "properties": properties})
        a.autoscale()
        a.set_aspect("equal")
        a.set(
            title=f"{family} · {registry['dataset_id']}",
            xlabel="Projected SUMO x (m)",
            ylabel="Projected SUMO y (m)",
        )
        for label in sorted(set(assignment["cluster_id"])):
            a.scatter([], [], color=palette(label % 10), label=f"C{label}", s=18)
        if family == "B":
            a.scatter([], [], color="#a7b3bc", label="Insufficient coverage", s=9)
        a.legend(fontsize=7)
    fig.suptitle(
        "Văn Thánh V2 · simulated profiles, provisional geometry · © OpenStreetMap contributors"
    )
    save(
        fig,
        dest,
        "v2-junction-and-corridor-map.png",
        provenance,
        [
            {
                "family": k,
                "model_id": entries[k][0]["model_id"],
                "dataset_id": entries[k][0]["dataset_id"],
                "network_version": entries[k][0]["network_version"],
                "seed": entries[k][0]["seed"],
                "sample_count": len(entries[k][1]),
                "feature_set": entries[k][0]["feature_schema"],
                "quality": entries[k][0]["data_quality"],
                "source": dataset.name + "/registries and evaluation assignments",
            }
            for k in ("B-shape", "C-shape")
        ],
    )
    payload = {
        "type": "FeatureCollection",
        "features": features,
        "schema_version": 1,
        "attribution": "© OpenStreetMap contributors, ODbL 1.0",
        "purpose": "descriptive_research_only",
        "network_version": "van-thanh-v2",
    }
    validate_infrastructure(payload)
    write_json(dest / "dashboard-cluster-layers.geojson", payload)


def curves(dataset, entries, dest, provenance):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), layout="constrained")
    sources = []
    for a, family in zip(axes, ("B", "C"), strict=True):
        key = f"{family}-shape"
        reg, assignment, _, _ = entries[key]
        panel = pd.read_csv(dataset / f"{family}-long-panel.csv", dtype={"entity_id": str})
        eval_panel = panel.loc[panel["split"].eq("evaluation")].merge(
            assignment[["entity_id", "cluster_id"]], on="entity_id", validate="many_to_one"
        )
        for label, profile in eval_panel.groupby("cluster_id"):
            run_mean = profile.groupby(["bin_s", "entity_id"])["flow_veh_h"].mean().unstack()
            a.plot(
                run_mean.index / 60,
                run_mean.median(axis=1),
                marker="o",
                label=f"C{label}, n={run_mean.shape[1]}",
            )
            a.fill_between(
                run_mean.index / 60,
                run_mean.quantile(0.25, axis=1),
                run_mean.quantile(0.75, axis=1),
                alpha=0.15,
            )
        a.set(
            title=f"{family} · median and IQR",
            xlabel="Simulation-time bin start (min)",
            ylabel="Flow proxy (veh/h)",
        )
        a.legend(fontsize=7)
        sources.append(
            {
                "model_id": reg["model_id"],
                "dataset_id": reg["dataset_id"],
                "network_version": reg["network_version"],
                "seed": reg["seed"],
                "sample_count": len(assignment),
                "feature_set": reg["feature_schema"],
                "classification": reg["data_quality"],
                "source": f"{family}-long-panel.csv",
            }
        )
    fig.suptitle("Traffic curves · V2 partial-window proxy, not 24-hour V/C")
    save(fig, dest, "v2-junction-corridor-flow-curves.png", provenance, sources)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dataset", type=Path)
    p.add_argument("models", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    figures(a.dataset, a.models, a.output)


if __name__ == "__main__":
    main()
