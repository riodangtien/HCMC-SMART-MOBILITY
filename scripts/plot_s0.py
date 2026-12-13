"""Render attributed cartography and measured S0 charts with Matplotlib's Agg backend."""

import argparse
import json
from pathlib import Path

import geopandas as gpd
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from shapely.geometry import Point

from scripts.prepare_network import ATTRIBUTION, load_osm, sha256
from scripts.run_smoke import ROOT, write_json

matplotlib.use("Agg")
ACCENT = "#235782"
ORANGE = "#a83c14"


def save(figure, output: Path, name: str) -> None:
    figure.savefig(output / f"{name}.png", dpi=165, facecolor="white", bbox_inches="tight")
    plt.close(figure)


def style(axis, title: str, y_label: str) -> None:
    axis.set_title(title, loc="left", fontweight="bold", fontsize=12)
    axis.set_ylabel(y_label)
    axis.grid(axis="y", alpha=0.25)
    axis.spines[["top", "right"]].set_visible(False)


def bounds(axis, boundary: gpd.GeoDataFrame) -> None:
    west, south, east, north = boundary.total_bounds
    axis.set_xlim(west - 30, east + 30)
    axis.set_ylim(south - 30, north + 30)
    axis.set_aspect("equal")
    axis.set_axis_off()


def map_base(bundle: Path) -> tuple[gpd.GeoDataFrame, gpd.GeoDataFrame]:
    edges = gpd.read_file(bundle / "edges.geojson").to_crs(32648)
    boundary = gpd.read_file(bundle / "boundary.geojson").to_crs(32648)
    return edges, boundary


def scope_map(bundle: Path, raw: Path, target: Path) -> None:
    edges, boundary = map_base(bundle)
    _, points, _ = load_osm(raw)
    data = json.loads(
        (ROOT / "datasets/metadata/van-thanh-study.json").read_text(encoding="utf-8-sig")
    )
    focus = gpd.GeoDataFrame(
        [{**row, "geometry": Point(points[row["osm_node"]])} for row in data["focus"]], crs=4326
    ).to_crs(32648)
    metro = gpd.GeoSeries(
        [
            Point(points[data["transit"][field]])
            for field in (
                "metro_osm_node",
                "east_metro_osm_node",
            )
        ],
        crs=4326,
    ).to_crs(32648)
    bus = gpd.GeoSeries([Point(points[data["transit"]["bus_stop_osm_node"]])], crs=4326).to_crs(
        32648
    )
    fig, ax = plt.subplots(figsize=(9, 8), layout="constrained")
    edges.plot(ax=ax, color="#cad2d8", linewidth=0.8)
    highlighted = edges[
        edges["name"].isin(
            [
                "Điện Biên Phủ",
                "Nguyễn Hữu Cảnh",
                "Nguyễn Văn Thương",
                "Xô Viết Nghệ Tĩnh",
                "Nguyễn Gia Trí",
            ]
        )
    ]
    highlighted.plot(ax=ax, color=ACCENT, linewidth=1.9)
    boundary.boundary.plot(ax=ax, color=ACCENT, linestyle="--", linewidth=1)
    focus.plot(ax=ax, color=ORANGE, markersize=32, zorder=6)
    offsets = [(6, 6), (4, 8), (5, -15), (7, 8), (5, -16), (6, 8), (6, 6)]
    for row, offset in zip(focus.itertuples(), offsets, strict=True):
        ax.annotate(
            row.id,
            (row.geometry.x, row.geometry.y),
            xytext=offset,
            textcoords="offset points",
            color=ORANGE,
            fontsize=10,
            fontweight="bold",
        )
    metro.plot(ax=ax, marker="^", color="#137b64", markersize=62, zorder=6)
    bus.plot(ax=ax, marker="s", color="#137b64", markersize=35, zorder=6)
    for point, label in zip(metro, ("Ga Văn Thánh", "Ga Tân Cảng"), strict=True):
        ax.annotate(
            label,
            (point.x, point.y),
            xytext=(6, -12),
            textcoords="offset points",
            fontsize=9,
            color="#0b5e4c",
        )
    ax.annotate(
        "Bến xe buýt",
        (bus.iloc[0].x, bus.iloc[0].y),
        xytext=(5, 4),
        textcoords="offset points",
        fontsize=9,
        color="#0b5e4c",
    )
    west, south, _, _ = boundary.total_bounds
    ax.plot([west + 50, west + 300], [south + 70, south + 70], color="#253139", lw=2)
    ax.text(west + 175, south + 84, "250 m", ha="center", fontsize=8)
    bounds(ax, boundary)
    ax.set_title(
        "Hành lang Văn Thánh · PROVISIONAL\n"
        "J1–J7: vị trí đề xuất khảo sát · Xanh lam: 5 trục đề xuất",
        loc="left",
        fontsize=13,
        fontweight="bold",
    )
    fig.supxlabel(
        f"{ATTRIBUTION} · ODbL 1.0 · openstreetmap.org/copyright · EPSG:32648", fontsize=9
    )
    save(fig, target, "study-area")


def interval_series(edges: pd.DataFrame) -> pd.DataFrame:
    frame = edges.assign(distance=edges["speed_mps"] * edges["vehicle_seconds"])
    summary = frame.groupby("end_s", as_index=False).agg(
        distance=("distance", "sum"),
        exposure=("vehicle_seconds", "sum"),
        flow=("left_veh", "sum"),
        waiting=("waiting_vehicle_s", "sum"),
    )
    summary["speed"] = 3.6 * summary["distance"] / summary["exposure"].replace({0: np.nan})
    return summary


def charts(run: Path, target: Path) -> None:
    data = {
        name: pd.read_parquet(run / f"{name}.parquet")
        for name in (
            "network-series",
            "edge-series",
            "trips",
            "vehicle-kpi",
        )
    }
    series = data["network-series"]
    interval = interval_series(data["edge-series"])
    fig, axes = plt.subplots(3, 2, figsize=(12, 10), layout="constrained")
    indicators = [
        (series["sim_time_s"], series["active_vehicles"], "Xe đang hoạt động", "xe"),
        (interval["end_s"], interval["speed"], "Tốc độ mạng theo phút", "km/h"),
        (interval["end_s"], interval["waiting"], "Tổng chờ theo phút", "xe·giây"),
        (interval["end_s"], interval["flow"], "Lượt qua cuối cạnh theo phút", "lượt"),
    ]
    for axis, (x, y, title, unit) in zip(axes.flat, indicators, strict=False):
        axis.plot(x / 60, y, color=ACCENT, linewidth=1.8)
        axis.set_xlabel("Phút mô phỏng")
        style(axis, title, unit)
    trips = data["trips"]
    histogram = axes[2, 0]
    histogram.hist(trips.loc[trips["completed"], "duration_s"].dropna(), bins=16, color=ACCENT)
    histogram.set_xlabel("Thời gian chuyến (giây)")
    style(histogram, "Phân bố thời gian chuyến đã hoàn thành", "chuyến")
    kinds = data["vehicle-kpi"]
    axes[2, 1].bar(kinds["vehicle_type"], kinds["duration_median_s"], color=ACCENT)
    style(axes[2, 1], "Trung vị theo loại xe đã hoàn thành", "giây")
    fig.suptitle(f"S0 · {run.name} · SIMULATED từ nhu cầu SYNTHETIC", fontweight="bold")
    save(fig, target, "s0-charts")


def heatmaps(bundle: Path, run: Path, target: Path) -> None:
    edges, boundary = map_base(bundle)
    samples = pd.read_parquet(run / "edge-series.parquet")
    samples = samples.loc[samples["vehicle_seconds"] > 0].copy()
    samples["travel"] = samples["speed_mps"] * samples["vehicle_seconds"]
    agg = samples.groupby("edge_id", as_index=False).agg(
        time=("vehicle_seconds", "sum"),
        distance=("travel", "sum"),
        density=("density_veh_km", "mean"),
    )
    agg["speed_kmh"] = 3.6 * agg["distance"] / agg["time"]
    layer = edges.merge(agg, on="edge_id", how="left", validate="one_to_one")
    layer["flagged"] = (layer["density"] >= 20) & (
        layer["speed_kmh"] < 0.5 * 3.6 * layer["speed_sumo_mps"]
    )
    fig, axes = plt.subplots(1, 3, figsize=(15, 7), layout="constrained")
    for ax, col, title, cmap in (
        (axes[0], "density", "Mật độ trung bình (xe/km)", "plasma"),
        (axes[1], "speed_kmh", "Tốc độ theo thời gian xe (km/h)", "viridis"),
    ):
        edges.plot(ax=ax, color="#e0e5e8", linewidth=0.6)
        layer.loc[layer[col].notna()].plot(ax=ax, column=col, cmap=cmap, legend=True, linewidth=1.5)
        bounds(ax, boundary)
        ax.set_title(title, loc="left", fontsize=11)
    edges.plot(ax=axes[2], color="#e0e5e8", linewidth=0.6)
    flagged = layer.loc[layer["flagged"]]
    if not flagged.empty:
        flagged.plot(ax=axes[2], color=ORANGE, linewidth=2.0)
    bounds(axes[2], boundary)
    axes[2].set_title(
        f"Cờ quá tải thử nghiệm · {len(flagged)} cạnh\n≥20 xe/km và tốc độ <50% giới hạn SUMO",
        loc="left",
        fontsize=11,
    )
    fig.suptitle(f"S0 · {run.name} · SIMULATED", fontweight="bold")
    fig.supxlabel(
        f"{ATTRIBUTION} · ODbL 1.0 · openstreetmap.org/copyright\n"
        "Xám: không có mẫu hợp lệ hoặc dưới ngưỡng (khung phải).",
        fontsize=9,
    )
    save(fig, target, "s0-heatmaps")
    flagged.drop(columns="geometry").to_csv(target / "overload-indicator.csv", index=False)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--raw", type=Path, default=ROOT / "datasets/raw/van-thanh.osm.xml")
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    args = parser.parse_args()
    report = json.loads((args.run / "manifest.json").read_text(encoding="utf-8"))
    if report["status"] != "completed" or report["network_sha256"] != sha256(
        args.bundle / "network.net.xml"
    ):
        raise ValueError("Plot requires a completed run from the selected network.")
    args.target.mkdir(parents=True, exist_ok=False)
    scope_map(args.bundle, args.raw, args.target)
    charts(args.run, args.target)
    heatmaps(args.bundle, args.run, args.target)
    write_json(
        args.target / "plot-provenance.json",
        {
            "run_id": report["run_id"],
            "data_class": "simulated",
            "network_sha256": report["network_sha256"],
            "osm_sha256": sha256(args.raw),
            "source_table_sha256": {
                name: sha256(args.run / name)
                for name in (
                    "network-series.parquet",
                    "edge-series.parquet",
                    "trips.parquet",
                    "vehicle-kpi.parquet",
                )
            },
            "overload_screen": {"minimum_density_veh_km": 20, "maximum_speed_limit_fraction": 0.5},
        },
    )


if __name__ == "__main__":
    main()
