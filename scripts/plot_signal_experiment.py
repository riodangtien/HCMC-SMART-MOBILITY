"""Build research charts from the registered Phase 03D evaluation tables."""

import argparse
from pathlib import Path

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from scripts.run_signal_experiment import BUNDLE

POLICY = ("fixed", "actuated", "pressure", "forecast-off", "forecast-on")
LABELS = {
    "fixed": "S0",
    "actuated": "Actuated",
    "pressure": "Pressure",
    "forecast-off": "Forecast off",
    "forecast-on": "Forecast on",
}
COLORS = ["#526879", "#278772", "#6a529d", "#8c5b35", "#d47b38"]
CASES = ["smoke", "offpeak", "morning", "afternoon", "dense"]


def finish(fig, out, path):
    fig.savefig(out / path, dpi=165, facecolor="white")
    plt.close(fig)


def line(ax, frame, y, title, ylabel):
    for key, part in frame.groupby("policy"):
        ax.plot(part.time_s / 60, part[y], label=LABELS[key], linewidth=1)
    ax.set(title=title, xlabel="Simulation minute", ylabel=ylabel)
    ax.legend(fontsize=8)


def compare(path, out):
    summaries = pd.read_csv(path / "run-kpis.csv")
    fig, axes = plt.subplots(3, 2, figsize=(12, 10), layout="constrained")
    conf = (
        ("duration_mean_s", "Mean travel time · completed trips", "s"),
        ("waiting_p95_s_departed", "P95 wait · departed vehicles", "s"),
        ("completed_vehicles", "Arrivals before cutoff", "vehicles"),
        ("completion_rate", "Scheduled vehicles arriving", "fraction"),
        ("teleport_starts", "Teleports", "events"),
        ("collision_vehicle_involvements", "Collision vehicle involvements", "count"),
    )
    for ax, (key, title, label) in zip(axes.flat, conf, strict=True):
        data = summaries.pivot(index="case", columns="policy", values=key).reindex(CASES)[
            list(POLICY)
        ]
        data.rename(columns=LABELS).plot.bar(ax=ax, color=COLORS, legend=False)
        ax.set(title=title, xlabel="", ylabel=label)
        ax.tick_params(axis="x", rotation=0)
    axes[0, 0].legend(fontsize=7, ncols=2)
    fig.suptitle("SUMO Văn Thánh · Paired demand and seed · One adaptive junction")
    finish(fig, out, "01-network-kpis.png")


def detailed(path, out):
    trace = pd.read_csv(path / "approach-observer.csv")
    t = trace.loc[trace.case.eq("afternoon")]
    q = t.groupby(["policy", "time_s"], as_index=False).queue_veh.sum(min_count=1)
    q = q.loc[q.time_s.between(600, 2400)]
    speed = pd.read_csv(path / "network-speed.csv").rename(columns={"end_s": "time_s"})
    speed = speed.loc[speed.case.eq("afternoon")]
    directions = pd.read_csv(path / "by-approach.csv", dtype={"incoming_edge_id": str})
    dirs = directions.loc[directions.case.eq("afternoon")]
    fig, axes = plt.subplots(2, 2, figsize=(12, 7.5), layout="constrained")
    line(axes[0, 0], q, "queue_veh", "Approach queue · seed 7104", "halting vehicles")
    line(axes[0, 1], speed, "network_speed_mps", "Network speed · seed 7104", "m/s")
    wide = dirs.pivot(
        index="incoming_edge_id", columns="policy", values="sampled_wait_p95_s_per_present_vehicle"
    )[list(POLICY)]
    wide.rename(columns=LABELS).plot.bar(ax=axes[1, 0], color=COLORS, rot=0)
    axes[1, 0].set(
        title="P95 sampled mean wait by approach", xlabel="SUMO incoming edge", ylabel="s"
    )
    stats = pd.read_csv(path / "run-kpis.csv")
    seeds = stats.groupby("policy")[["phase_transitions", "fallbacks"]].sum().reindex(POLICY)
    seeds.index = [LABELS[p] for p in seeds.index]
    seeds.plot.bar(ax=axes[1, 1], color=["#526879", "#d47b38"], rot=25)
    axes[1, 1].set(
        title="Realized phase transitions and native fallbacks", xlabel="", ylabel="events"
    )
    finish(fig, out, "02-queue-speed-and-fairness.png")


def ablation(path, out):
    pair = pd.read_csv(path / "paired-deltas.csv")
    comparison = pair.loc[pair.reference.eq("forecast-off") & pair.candidate.eq("forecast-on")]
    summary = pd.read_csv(path / "run-kpis.csv")
    traces = pd.read_csv(path / "signal-timeline.csv")
    fig, axes = plt.subplots(2, 2, figsize=(12.5, 7.8), layout="constrained")
    changes = (
        ("mean_all_scheduled_system_time_lower_bound_s", "All-scheduled time lower bound", "s"),
        ("waiting_mean_s_departed", "Mean waiting · departed trips", "s"),
    )
    for ax, (key, title, unit) in zip(axes[0], changes, strict=True):
        values = comparison.loc[comparison.metric.eq(key)].set_index("case").reindex(CASES).delta
        values.plot.bar(ax=ax, rot=0, color="#278772")
        ax.axhline(0, color="0.2", linewidth=0.8)
        ax.set(title=f"Forecast on − off · {title}", xlabel="", ylabel=unit)
    active = summary.loc[summary.policy.eq("forecast-on")].set_index("case").reindex(CASES)
    active[["inference_calls", "forecast_nonzero_decisions"]].plot.bar(
        ax=axes[1, 0], color=["#526879", "#d47b38"], rot=0
    )
    axes[1, 0].set(
        title="Inference batches and decisions with nonzero H5 input", xlabel="", ylabel="count"
    )
    check = traces.loc[
        traces.case.eq("afternoon") & traces.policy.isin(["fixed", "forecast-on", "forecast-off"])
    ]
    for i, (name, frame) in enumerate(check.groupby("policy")):
        clipped = frame.loc[frame.time_s.between(1200, 1375)]
        axes[1, 1].step(clipped.time_s, clipped.phase + i * 5, where="post", label=LABELS[name])
    axes[1, 1].set(
        title="Realized SUMO signal sequence · seed 7104",
        xlabel="Simulation second",
        ylabel="Native phase plus series offset",
    )
    axes[1, 1].legend(fontsize=8)
    finish(fig, out, "03-forecast-and-actual-signal.png")


def map_queue(path, bundle, out):
    network = gpd.read_file(bundle / "edges.geojson")
    queues = pd.read_csv(path / "by-approach.csv", dtype={"incoming_edge_id": str})
    q = queues.loc[queues.case.eq("afternoon") & queues.policy.eq("forecast-on")]
    selection = network.merge(q, left_on="edge_id", right_on="incoming_edge_id")
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 6.2), layout="constrained")
    for item in (a, b):
        network.plot(ax=item, color="#dbdfdf", linewidth=0.6)
        item.set_axis_off()
    selection.plot(column="queue_mean_veh", ax=a, legend=True, cmap="plasma", linewidth=6)
    selection.plot(column="queue_mean_veh", ax=b, legend=False, cmap="plasma", linewidth=6)
    bounds = selection.total_bounds
    x_center = float(np.mean(bounds[[0, 2]]))
    y_center = float(np.mean(bounds[[1, 3]]))
    b.set(xlim=(x_center - 0.0010, x_center + 0.0010), ylim=(y_center - 0.0009, y_center + 0.0009))
    for _, row in selection.iterrows():
        point = row.geometry.centroid
        b.annotate(row.edge_id, (point.x, point.y), xytext=(5, 8), textcoords="offset points")
    a.set_title("Văn Thánh network · controlled approaches")
    b.set_title("Mean halting vehicles · forecast on · seed 7104")
    fig.text(0.5, 0.025, "© OpenStreetMap contributors · ODbL 1.0 · simulation only", ha="center")
    finish(fig, out, "04-approach-heatmap.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("analysis", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--bundle", type=Path, default=BUNDLE)
    opts = parser.parse_args()
    opts.output.mkdir(parents=True, exist_ok=False)
    compare(opts.analysis, opts.output)
    detailed(opts.analysis, opts.output)
    ablation(opts.analysis, opts.output)
    map_queue(opts.analysis, opts.bundle, opts.output)


if __name__ == "__main__":
    main()
