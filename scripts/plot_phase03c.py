"""Rebuild the Phase 03C atlas from frozen metrics, predictions and OSM geometry."""

import argparse
from pathlib import Path

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from scripts.run_smoke import ROOT

LABELS = {
    "persistence": "Persistence",
    "historical-median": "Historical median",
    "ridge": "Ridge",
    "random-forest": "Random forest",
    "hist-gradient-boosting": "HistGB",
    "arima": "ARIMA",
    "lstm": "LSTM",
    "stgcn": "STGCN",
}


def finish(fig, directory, name):
    fig.savefig(directory / name, dpi=170, facecolor="white")
    plt.close(fig)


def scores_chart(eval_dir, out):
    metrics = pd.read_csv(eval_dir / "common-eight-metrics.csv")
    simple = metrics.loc[metrics.slice.eq("aggregate")]
    fig, axes = plt.subplots(2, 2, figsize=(13, 8), layout="constrained")
    for ax, field in zip(axes[0], ("mae_kmh", "rmse_kmh"), strict=True):
        chart = simple.pivot(index="model_id", columns="horizon_s", values=field).reindex(LABELS)
        chart.index = [LABELS[i] for i in chart.index]
        chart.rename(columns={300: "H5", 900: "H15"}).plot.bar(ax=ax, color=["#007e87", "#e18e36"])
        ax.set(xlabel="", ylabel="km/h", title=field.split("_")[0].upper())
        ax.tick_params(axis="x", rotation=30)
    ref = metrics.loc[metrics.slice.eq("by_load") & metrics.horizon_s.eq(900)]
    chart = ref.pivot(index="group", columns="model_id", values="mae_kmh").rename(columns=LABELS)
    chart[["Persistence", "HistGB", "ARIMA", "LSTM", "STGCN"]].plot(marker="o", ax=axes[1, 0])
    axes[1, 0].set(
        xlabel="Scheduled synthetic vehicles",
        ylabel="MAE (km/h)",
        title="H15 by load on common keys",
    )
    focus = pd.read_csv(eval_dir / "focus-metrics.csv")
    filt = focus.cohort.eq("full-network") & focus.horizon_s.eq(900)
    wide = (
        focus.loc[filt]
        .pivot(index="focus", columns="model_id", values="mae_kmh")
        .rename(columns=LABELS)
    )
    wide[["Persistence", "HistGB", "Ridge"]].plot.bar(ax=axes[1, 1])
    axes[1, 1].set(
        xlabel="120 m focus area",
        ylabel="MAE (km/h)",
        title="H15 near J1–J7, full eligible network",
    )
    axes[1, 1].tick_params(axis="x", rotation=0)
    fig.suptitle("Final holdout · SUMO Văn Thánh")
    finish(fig, out, "01-final-scores.png")


def training_chart(eval_dir, train_dir, out):
    loss = pd.read_csv(train_dir / "training-loss.csv")
    abl = pd.read_csv(eval_dir / "ablation-metrics.csv")
    agg = abl.loc[abl.slice.eq("aggregate")]
    fig, axes = plt.subplots(2, 2, figsize=(13, 8), layout="constrained")
    for ax, name in zip(axes[0], ("lstm", "stgcn"), strict=True):
        data = loss.loc[loss.model_id.eq(name)]
        ax.plot(data.epoch, data.train_l1_normalized, marker=".", label="Train")
        ax.plot(data.epoch, data.validation_l1_normalized, marker="o", label="Validation")
        epoch = data.loc[data.validation_l1_normalized.idxmin(), "epoch"]
        ax.axvline(epoch, color="0.65", linestyle=":", label="Best validation checkpoint")
        ax.set(xlabel="Epoch", ylabel="Normalized masked L1", title=LABELS[name])
        ax.legend()
    bars = agg.groupby("model_id").mae_kmh.mean().sort_values()
    bars.plot.barh(ax=axes[1, 0], color="#007e87")
    axes[1, 0].set(xlabel="Mean MAE H5/H15 (km/h)", ylabel="", title="Validation ablations")
    curve = agg.loc[agg.model_id.isin(["stgcn-fewer-runs", "stgcn"])]
    for horizon, group in curve.groupby("horizon_s"):
        x = group.model_id.map({"stgcn-fewer-runs": 8, "stgcn": 18})
        keep = np.argsort(x)
        axes[1, 1].plot(x.iloc[keep], group.mae_kmh.iloc[keep], "o-", label=f"H{horizon // 60}")
    axes[1, 1].set(
        xlabel="Train runs", ylabel="Validation MAE (km/h)", title="Two-point learning curve"
    )
    axes[1, 1].legend()
    finish(fig, out, "02-training-validation.png")


def residual_chart(eval_dir, train_dir, out):
    table = pd.read_parquet(eval_dir / "common-eight-predictions.parquet")
    table = table.loc[table.horizon_s.eq(900)].copy()
    table["resid"] = 3.6 * (table.prediction_mps - table.target_mps)
    fig, ax = plt.subplots(2, 2, figsize=(13, 8), layout="constrained")
    subset = table.loc[table.model_id.eq("hist-gradient-boosting")]
    group = subset.groupby(["run_id", "edge_id"]).size().sort_values(ascending=False).index[0]
    timeline = subset.loc[subset.run_id.eq(group[0]) & subset.edge_id.eq(group[1])]
    x = timeline.target_end_s / 60
    ax[0, 0].plot(x, timeline.target_mps * 3.6, ".-", label="Observed in SUMO")
    ax[0, 0].plot(x, timeline.prediction_mps * 3.6, ".-", label="HistGB")
    ax[0, 0].legend()
    ax[0, 0].set(xlabel="Target minute", ylabel="km/h", title=f"H15 · {group[0]} / {group[1]}")
    for name in ("persistence", "hist-gradient-boosting", "lstm", "stgcn"):
        d = table.loc[table.model_id.eq(name)]
        ax[0, 1].hist(d.resid, bins=np.arange(-65, 67, 2), histtype="step", label=LABELS[name])
    ax[0, 1].set(xlabel="Predicted − actual (km/h)", ylabel="Key count", title="H15 residuals")
    ax[0, 1].legend()
    image = (
        table.assign(abs_error=table.resid.abs())
        .groupby(["model_id", "run_id"])
        .abs_error.mean()
        .unstack()
        .reindex(LABELS)
    )
    plot = ax[1, 0].imshow(image, cmap="magma", aspect="auto")
    ax[1, 0].set_xticks(range(len(image.columns)), [c.split("-")[-1] for c in image.columns])
    ax[1, 0].set_yticks(range(len(image.index)), LABELS.values())
    ax[1, 0].set(xlabel="Run seed", title="H15 mean absolute error per run")
    fig.colorbar(plot, ax=ax[1, 0], label="km/h")
    bench = pd.read_csv(train_dir / "resource-benchmark.csv")
    bench = bench.loc[bench.model_id.isin(LABELS)].groupby("model_id").wall_s.max().reindex(LABELS)
    bench.index = [LABELS[n] for n in bench.index]
    bench.plot.barh(ax=ax[1, 1], color="#597897")
    ax[1, 1].set(
        xlabel="Fit wall seconds, log scale",
        ylabel="",
        title="CPU fit cost (GPU unused)",
        xscale="log",
    )
    finish(fig, out, "03-residuals-resources.png")


def map_chart(eval_dir, bundle, out):
    index = pd.read_csv(eval_dir / "edge-coverage.csv", dtype={"edge_id": str})
    network = gpd.read_file(bundle / "edges.geojson").merge(index, on="edge_id", how="left")
    near = pd.read_csv(eval_dir / "focus-edge-membership.csv", dtype={"edge_id": str})
    fig, ax = plt.subplots(1, 2, figsize=(13, 6), layout="constrained")
    for a in ax:
        network.plot(color="#dedede", ax=a, linewidth=0.5)
        a.set_axis_off()
    chosen = network.loc[network.in_graph.eq(True)]
    chosen.plot(column="current_speed_n", legend=True, cmap="viridis", ax=ax[0], linewidth=2)
    ax[0].set_title("64 training-selected edges · holdout speed counts")
    palette = list(plt.get_cmap("tab10").colors)
    for i, (name, group) in enumerate(near.groupby("focus")):
        edges = network.loc[network.edge_id.isin(group.edge_id)]
        edges.plot(ax=ax[1], color=palette[i], linewidth=1.5)
        center = edges.geometry.union_all().centroid
        ax[1].text(center.x, center.y, name, fontsize=9, fontweight="bold", color=palette[i])
    ax[1].set_title("J1–J7 · 120 m from OSM node")
    fig.text(0.5, 0.02, "© OpenStreetMap contributors · ODbL 1.0 · area PROVISIONAL", ha="center")
    finish(fig, out, "04-graph-coverage.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evaluation", type=Path)
    parser.add_argument("training", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--bundle", type=Path, default=ROOT / "datasets/processed/van-thanh-v2")
    args = parser.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    scores_chart(args.evaluation, args.output)
    training_chart(args.evaluation, args.training, args.output)
    residual_chart(args.evaluation, args.training, args.output)
    map_chart(args.evaluation, args.bundle, args.output)


if __name__ == "__main__":
    main()
