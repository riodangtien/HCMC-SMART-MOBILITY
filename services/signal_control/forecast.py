"""Pin the Phase 03C HistGB artifact and constrain use of S0-trained predictions."""

from collections import defaultdict
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.prepare_network import sha256
from services.ai_engine.advanced_inference import MODEL_VERSION, ForecastEngine, read_json

STATIC = (
    "length_m",
    "speed_limit_mps",
    "lane_count",
    "in_degree",
    "out_degree",
    "direction_sin",
    "direction_cos",
)
SYNTHETIC_HOUR = {"offpeak": 12, "morning": 7, "afternoon": 17, "dense": 8}


class ForecastAdapter:
    def __init__(self, training, dataset, registry_id, expected_graph, target_edges, profile):
        self.graph = expected_graph
        self.targets = sorted(target_edges)
        self.clock = datetime(
            2026, 12, 13, SYNTHETIC_HOUR[profile], tzinfo=timezone(timedelta(hours=7))
        )
        self.past = defaultdict(dict)
        self.calls = 0
        self.rows = 0
        self.failure = None
        self.engine = None
        self.static = {}
        self.links = {}
        self.envelope = {}
        try:
            self._load(training, dataset, registry_id)
        except (ValueError, KeyError, OSError) as exc:
            self.failure = f"engine_unavailable:{type(exc).__name__}"

    def _load(self, training, dataset, registry_id):
        candidate = ForecastEngine.load(training, registry_id=registry_id, trusted_local=True)
        meta = read_json(dataset / "dataset.json")
        if (
            candidate.registry["model_id"] != "hist-gradient-boosting"
            or candidate.registry["graph_sha256"] != self.graph
            or meta["network_sha256"] != self.graph
            or meta["dataset_version"] != candidate.registry["data_version"]
        ):
            raise ValueError("Expected the pinned Phase 03C dataset, graph and HistGB.")
        for filename in (
            "features.parquet",
            "directed-adjacency.parquet",
            "spatial-neighbors.parquet",
        ):
            if sha256(dataset / filename) != meta["file_sha256"][filename]:
                raise ValueError(f"Dataset artifact changed: {filename}")
        turns = pd.read_parquet(dataset / "directed-adjacency.parquet")
        spatial = pd.read_parquet(dataset / "spatial-neighbors.parquet")
        for edge in self.targets:
            near = spatial.loc[spatial.target.eq(edge), "source"].tolist()
            self.links[edge] = {
                "incoming": turns.loc[turns.next_edge_id.eq(edge), "edge_id"].tolist(),
                "outgoing": turns.loc[turns.edge_id.eq(edge), "next_edge_id"].tolist(),
                "spatial": near,
            }
        features = pd.read_parquet(
            dataset / "features.parquet",
            columns=[*STATIC, "edge_id", "speed_mps", "density_veh_km"],
            filters=[("split", "==", "train"), ("edge_id", "in", self.targets)],
        )
        for edge, part in features.groupby("edge_id"):
            self.static[edge] = {key: float(part[key].iloc[0]) for key in STATIC}
            rows = part.dropna(subset=["speed_mps", "density_veh_km"])
            if len(rows) >= 40:
                self.envelope[edge] = {
                    key: (float(values.quantile(0.01)), float(values.quantile(0.99)))
                    for key, values in rows[["speed_mps", "density_veh_km"]].items()
                }
        self.engine = candidate

    def required_edges(self):
        return set(self.targets) | {
            n for groups in self.links.values() for values in groups.values() for n in values
        }

    def _feature(self, current, t, edge):
        source = current[edge]
        values = {**self.static.get(edge, {}), **source, "green_fraction": None}
        history = [self.past[edge].get(t - lag * 60) for lag in range(1, 4)]
        for index, value in enumerate(history, 1):
            values[f"speed_lag_{index}"] = value
        usable = [v for v in [source["speed_mps"], *history] if v is not None]
        values.update(
            speed_roll_mean=float(np.mean(usable)),
            speed_roll_std=float(np.std(usable)),
            speed_roll_count=len(usable),
        )
        speed_limit = values.get("speed_limit_mps")
        values["congestion_indicator"] = (
            float(source["speed_mps"] < speed_limit / 2) if speed_limit else None
        )
        for key, neighbors in self.links.get(edge, {}).items():
            speeds = [current[n]["speed_mps"] for n in neighbors if current.get(n)]
            values[f"{key}_speed"] = float(np.mean(speeds)) if speeds else None
            values[f"{key}_sample_count"] = len(speeds)
        return values

    def assess(self, closed, t):
        if not self.engine:
            return {
                edge: {
                    "status": "UNAVAILABLE",
                    "used": False,
                    "as_of_s": t,
                    "reason": self.failure or "engine_unavailable",
                }
                for edge in self.targets
            }
        out, requests = {}, []
        stamp = (self.clock + timedelta(seconds=t)).isoformat()
        for edge in self.targets:
            source = closed.get(edge)
            if source is None:
                out[edge] = {
                    "status": "UNKNOWN",
                    "used": False,
                    "as_of_s": t,
                    "reason": "no_valid_closed_edge_minute",
                }
            else:
                for horizon in (300, 900):
                    requests.append(
                        {
                            "edge_id": edge,
                            "horizon_s": horizon,
                            "graph_sha256": self.graph,
                            "model_version": MODEL_VERSION,
                            "data_version": self.engine.registry["data_version"],
                            "feature_end": stamp,
                            "as_of": stamp,
                            "features": self._feature(closed, t, edge),
                        }
                    )
        if requests:
            self.calls += 1
            self.rows += len(requests)
            with threadpool_limits(limits=2):
                responses = self.engine.batch_predict(requests)
            for request, result in zip(requests, responses, strict=True):
                edge = request["edge_id"]
                feature = request["features"]
                speed = result["speed_mps"]
                limit = feature.get("speed_limit_mps")
                bounds = self.envelope.get(edge)
                inside = bounds is not None and all(
                    max(0, low - 0.25 * (high - low))
                    <= feature[field]
                    <= high + 0.25 * (high - low)
                    for field, (low, high) in bounds.items()
                )
                valid = speed is not None and np.isfinite(speed) and 0 <= speed <= 45
                if request["horizon_s"] == 900:
                    out[edge].update(h15_mps=speed, h15_status=result["status"])
                    continue
                use = result["status"] == "AVAILABLE" and valid and inside and limit is not None
                out[edge] = {
                    "status": result["status"],
                    "used": use,
                    "as_of_s": t,
                    "h5_mps": speed,
                    "speed_origin_mps": feature["speed_mps"],
                    "inside_train_envelope": inside,
                    "slowdown_index": max(0, min(1, (feature["speed_mps"] - speed) / limit))
                    if use
                    else 0,
                    "reason": "pressure_adjustment_eligible"
                    if use
                    else (
                        "distribution_shift"
                        if not inside
                        else (
                            "invalid_forecast_value"
                            if not valid and result["status"] == "AVAILABLE"
                            else result["reason"]
                        )
                    ),
                }
        for edge in self.targets:
            value = closed.get(edge)
            self.past[edge][t] = value["speed_mps"] if value is not None else None
            self.past[edge].pop(t - 4 * 60, None)
        return out
