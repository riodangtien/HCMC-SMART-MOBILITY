"""Render measured forecast performance from the persisted test predictions."""

import argparse
import json
from pathlib import Path

import geopandas as gpd
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from scripts.prepare_network import sha256
from scripts.run_smoke import write_json

matplotlib.use("Agg")
PALETTE = {
    "persistence": "#475569",
    "historical-median": "#b45309",
    "ridge": "#1d4ed8",
    "random-forest": "#087f5b",
    "hist-gradient-boosting": "#a21caf",
}
LABEL = {
    "persistence": "Persistence",
    "historical-median": "Median lịch sử",
    "ridge": "Ridge",
    "random-forest": "Random Forest",
    "hist-gradient-boosting": "HistGB",
}


def style(axis, title, y_label):
    axis.set_title(title, loc="left", fontsize=11, fontweight="bold")
    axis.set_ylabel(y_label)
    axis.spines[["top", "right"]].set_visible(False)
    axis.grid(axis="y", alpha=0.2)


def render(output: Path, bundle: Path, target: Path) -> dict:
    metadata = json.loads((output / "evaluation.json").read_text(encoding="utf-8"))
    all_data = pd.read_parquet(output / "predictions.parquet")
    if set(all_data.dataset_version) != {metadata["dataset_version"]}:
        raise ValueError("Prediction version does not match plot metadata.")
    if sha256(output / "predictions.parquet") != metadata["prediction_sha256"]:
        raise ValueError("Prediction table hash changed.")
    df = all_data.loc[all_data["split"] == "test"].copy()
    df["actual_kmh"] = df.target_mps * 3.6
    df["predicted_kmh"] = df.prediction_mps * 3.6
    df["residual_kmh"] = df.predicted_kmh - df.actual_kmh
    df["abs_error_kmh"] = df.residual_kmh.abs()
    metrics = pd.read_csv(output / "metrics.csv")
    summary = metrics.loc[(metrics["split"] == "test") & (metrics["slice"] == "aggregate")]
    costs = pd.read_csv(output / "performance.csv")
    curves = pd.read_csv(output / "learning-curve.csv")
    target.mkdir(parents=True, exist_ok=False)
    fig, ax = plt.subplots(4, 2, figsize=(14, 13), layout="constrained")
    focus = df.loc[(df.horizon_s == 300) & (df.model_id == "persistence")]
    chosen = focus.groupby(["run_id", "edge_id"]).size().sort_values(ascending=False).index[0]
    sample = df.loc[(df.horizon_s == 300) & (df.run_id == chosen[0]) & (df.edge_id == chosen[1])]
    truth = sample.loc[sample.model_id == "persistence"].sort_values("target_end_s")
    ax[0, 0].plot(
        truth.target_end_s / 60, truth.actual_kmh, color="#111827", lw=2, label="SUMO target"
    )
    for model in ("persistence", "hist-gradient-boosting"):
        points = sample.loc[sample.model_id == model].sort_values("target_end_s")
        ax[0, 0].plot(
            points.target_end_s / 60,
            points.predicted_kmh,
            color=PALETTE[model],
            label=LABEL[model],
            alpha=0.85,
        )
    style(ax[0, 0], f"Actual / dự báo · 5 phút · cạnh {chosen[1]}", "km/h")
    ax[0, 0].set_xlabel(f"Phút mục tiêu · {chosen[0]}")
    ax[0, 0].legend(frameon=False, fontsize=8)
    for model in PALETTE:
        part = df.loc[(df.horizon_s == 300) & (df.model_id == model)].copy()
        bin_means = part.groupby(part.end_s // 300).abs_error_kmh.mean()
        ax[0, 1].plot(
            bin_means.index * 5, bin_means, color=PALETTE[model], label=LABEL[model], lw=1.2
        )
    style(ax[0, 1], "Sai số theo thời điểm phát dự báo · 5 phút", "MAE km/h")
    ax[0, 1].set_xlabel("Phút chạy mô phỏng, gộp các run")
    for model, color in PALETTE.items():
        row = summary.loc[summary.model_id == model].sort_values("horizon_s")
        ax[1, 0].plot(row.horizon_s / 60, row.mae_kmh, marker="o", color=color, label=LABEL[model])
    ax[1, 0].set_xticks([5, 15])
    ax[1, 0].set_xlabel("Horizon (phút)")
    style(ax[1, 0], "Sai số theo horizon", "MAE km/h")
    ax[1, 0].legend(frameon=False, fontsize=8, ncol=2)
    ordered = summary.loc[summary.horizon_s == 900].set_index("model_id").reindex(PALETTE)
    pos = np.arange(len(ordered))
    ax[1, 1].bar(pos - 0.18, ordered.mae_kmh, width=0.36, color="#2563eb", label="MAE")
    ax[1, 1].bar(pos + 0.18, ordered.rmse_kmh, width=0.36, color="#0e7490", label="RMSE")
    ax[1, 1].set_xticks(pos, [LABEL[x] for x in PALETTE], rotation=15, ha="right")
    ax[1, 1].legend(frameon=False)
    style(ax[1, 1], "Đối chiếu MAE và RMSE · 15 phút", "km/h")
    for model in ("persistence", "hist-gradient-boosting"):
        residual = df.loc[(df.horizon_s == 900) & (df.model_id == model), "residual_kmh"]
        ax[2, 0].hist(
            residual,
            bins=np.linspace(-55, 55, 45),
            density=True,
            histtype="step",
            lw=1.8,
            color=PALETTE[model],
            label=LABEL[model],
        )
    ax[2, 0].legend(frameon=False, fontsize=8)
    ax[2, 0].set_xlabel("Dự báo trừ SUMO (km/h)")
    style(ax[2, 0], "Phân bố residual · 15 phút", "mật độ")
    for horizon, group in curves.groupby("horizon_s"):
        ax[2, 1].plot(group.training_runs, group.mae_kmh, marker="o", label=f"{horizon // 60} phút")
    ax[2, 1].set_xlabel("Run huấn luyện")
    ax[2, 1].legend(frameon=False)
    style(ax[2, 1], "Learning curve Ridge · VALIDATION", "MAE km/h")
    for model in PALETTE:
        row = costs.loc[(costs.model_id == model) & (costs.horizon_s == 900)]
        ax[3, 0].scatter(
            row.training_seconds,
            row.batch_median_ms,
            color=PALETTE[model],
            label=LABEL[model],
            s=35,
        )
    ax[3, 0].set_xscale("log")
    ax[3, 0].set_xlabel("Thời gian fit (giây, log)")
    ax[3, 0].legend(frameon=False, fontsize=8, ncol=2)
    style(ax[3, 0], "Chi phí CPU · 15 phút", "ms / batch tối đa 512")
    density_labels = ["0–<10", "10–<25", "25–<50", "≥50"]
    for model in PALETTE:
        part = df.loc[(df.horizon_s == 900) & (df.model_id == model)].copy()
        part["bin"] = pd.cut(
            part.density_veh_km, [-1, 10, 25, 50, np.inf], right=False, labels=density_labels
        )
        values = part.groupby("bin", observed=False).abs_error_kmh.mean()
        ax[3, 1].plot(values.index.astype(str), values, marker="o", color=PALETTE[model])
    ax[3, 1].set_xlabel("Mật độ tại lúc dự báo (xe/km)")
    style(ax[3, 1], "Sai số theo mật độ · 15 phút", "MAE km/h")
    fig.suptitle(
        f"Dự báo tốc độ · {metadata['version']} · TEST SIMULATED, trừ learning curve\n"
        f"Dataset {metadata['dataset_version']} · H5/H15 · SUMO làm tham chiếu",
        fontsize=15,
        fontweight="bold",
    )
    fig.savefig(target / "forecast-evaluation.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    roads = gpd.read_file(bundle / "edges.geojson").to_crs(32648)
    source = df.loc[df.horizon_s == 900]
    fig, axes = plt.subplots(1, 2, figsize=(12, 6), layout="constrained")
    summaries = {}
    maximum = float(source.groupby(["model_id", "edge_id"]).abs_error_kmh.mean().quantile(0.95))
    for axis, model in zip(axes, ("persistence", "hist-gradient-boosting"), strict=True):
        values = source.loc[source.model_id == model].groupby("edge_id").abs_error_kmh.mean()
        summaries[model] = len(values)
        panel = roads.join(values, on="edge_id")
        roads.plot(ax=axis, color="#d6dee5", linewidth=0.55)
        panel.loc[panel.abs_error_kmh.notna()].plot(
            ax=axis,
            column="abs_error_kmh",
            cmap="magma",
            vmin=0,
            vmax=max(maximum, 1),
            linewidth=1.4,
            legend=True,
        )
        axis.set_axis_off()
        axis.set_title(f"{LABEL[model]} · MAE km/h · {len(values)} cạnh", loc="left")
    fig.suptitle(
        f"Sai số theo cạnh · 15 phút · TEST SIMULATED\n"
        f"{metadata['version']} / {metadata['dataset_version']}",
        fontweight="bold",
    )
    fig.supxlabel(
        "© OpenStreetMap contributors · ODbL 1.0 · Màu xám: cạnh thiếu nhãn hợp lệ.\n"
        "Thang màu chặn tại P95 của MAE theo cạnh, không loại cạnh khỏi số liệu."
    )
    fig.savefig(target / "forecast-error-map.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    index = {
        "run_id": chosen[0],
        "actual_vs_pred_edge_id": str(chosen[1]),
        "data_class": "simulated",
        "model_version": metadata["version"],
        "dataset_version": metadata["dataset_version"],
        "evaluation_split": "test",
        "learning_curve_split": "validation",
        "horizons_s": [300, 900],
        "speed_units": "km/h",
        "map_covered_edges": summaries,
        "prediction_sha256": metadata["prediction_sha256"],
        "evaluation_table_sha256": sha256(output / "metrics.csv"),
    }
    write_json(target / "plot-provenance.json", index)
    return index


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evaluation", type=Path, required=True)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    args = parser.parse_args()
    print(render(args.evaluation, args.bundle, args.target))


if __name__ == "__main__":
    main()
