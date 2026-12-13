"""Trusted, local, CPU inference for the full-network candidate selected at validation."""

import json
import logging
import math
import platform
from collections.abc import Mapping
from datetime import datetime, timedelta
from numbers import Real
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn

from scripts.prepare_network import sha256
from scripts.run_smoke import fingerprint
from services.ai_engine.dataset import HORIZONS_S
from services.ai_engine.dataset_v2 import SAFE_FEATURES
from services.ai_engine.models import MODEL_IDS

MODEL_VERSION = "phase03c-v2-cpu-1"
LOGGER = logging.getLogger(__name__)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify_registry(root, registry_id):
    data = read_json(root / "frozen-selection.json")
    payload = {k: v for k, v in data.items() if k != "registry_id"}
    if (
        data["registry_id"] != registry_id
        or fingerprint(payload) != registry_id
        or data["model_version"] != MODEL_VERSION
        or data["model_id"] not in MODEL_IDS
        or data["validation_only"] is not True
    ):
        raise ValueError("Untrusted or incompatible model registry.")
    return data


def features_for(name):
    if name == "historical-median":
        return ["edge_id", "synthetic_time_of_day_s"]
    if name == "persistence":
        return ["speed_mps"]
    return SAFE_FEATURES


def aware_time(value):
    if not isinstance(value, str):
        raise ValueError("Timestamp must be an ISO 8601 string.")
    result = datetime.fromisoformat(value)
    if result.utcoffset() is None:
        raise ValueError("Timestamp requires UTC offset.")
    return result


def valid_speed(value):
    return (
        isinstance(value, Real)
        and not isinstance(value, bool)
        and math.isfinite(value)
        and value >= 0
    )


class ForecastEngine:
    def __init__(self, registry, loaded):
        self.registry = registry
        self.edges = frozenset(registry["network_edge_ids"])
        self.loaded = loaded

    @classmethod
    def load(cls, root: Path, *, registry_id: str, trusted_local=False):
        if not trusted_local:
            raise ValueError("Joblib requires explicit provenance from local training.")
        root = root.resolve()
        registry = verify_registry(root, registry_id)
        loaded = {}
        name = registry["model_id"]
        for horizon in HORIZONS_S:
            prefix = Path("artifacts") / name / str(horizon)
            try:
                for file in ("metadata.json", "model.joblib"):
                    rel = prefix / file
                    full = (root / rel).resolve()
                    if (
                        not full.is_relative_to(root)
                        or sha256(full) != registry["artifact_manifest"][rel.as_posix()]
                    ):
                        raise ValueError("Artifact digest or location mismatch.")
                meta = read_json(root / prefix / "metadata.json")
                expected = {
                    "model_id": name,
                    "horizon_s": horizon,
                    "model_version": MODEL_VERSION,
                    "data_version": registry["data_version"],
                    "graph_sha256": registry["graph_sha256"],
                    "feature_columns": features_for(name),
                    "python_version": platform.python_version(),
                    "sklearn_version": sklearn.__version__,
                }
                if any(meta[k] != value for k, value in expected.items()):
                    raise ValueError("Model metadata mismatch.")
                loaded[horizon] = joblib.load(root / prefix / "model.joblib")
            except Exception as exc:
                LOGGER.warning(
                    "forecast_artifact_unavailable horizon=%d error_type=%s",
                    horizon,
                    type(exc).__name__,
                )
        return cls(registry, loaded)

    def validate(self, request):
        if not isinstance(request, Mapping):
            return "UNAVAILABLE", "invalid_request", None
        if (
            request.get("model_version") != MODEL_VERSION
            or request.get("data_version") != self.registry["data_version"]
            or request.get("graph_sha256") != self.registry["graph_sha256"]
        ):
            return "UNAVAILABLE", "version_or_graph_mismatch", None
        horizon = request.get("horizon_s")
        edge = request.get("edge_id")
        if (
            type(horizon) is not int
            or horizon not in HORIZONS_S
            or not isinstance(edge, str)
            or edge not in self.edges
        ):
            return "UNAVAILABLE", "unsupported_edge_or_horizon", None
        try:
            end = aware_time(request.get("feature_end"))
            as_of = aware_time(request.get("as_of"))
            if (
                end.second
                or end.microsecond
                or not timedelta(0) <= as_of - end <= timedelta(minutes=2)
            ):
                raise ValueError("Feature origin is stale, future or not minute aligned.")
        except (TypeError, ValueError, OverflowError):
            return "UNAVAILABLE", "invalid_or_stale_timestamp", None
        values = request.get("features")
        if not isinstance(values, Mapping) or any(f not in SAFE_FEATURES for f in values):
            return "UNAVAILABLE", "invalid_feature_schema", None
        speed = values.get("speed_mps")
        if speed is None:
            return "UNKNOWN", "missing_current_speed", None
        if not valid_speed(speed):
            return "UNAVAILABLE", "invalid_current_speed", None
        for value in values.values():
            if value is not None and (
                not isinstance(value, Real) or isinstance(value, bool) or not math.isfinite(value)
            ):
                return "UNAVAILABLE", "invalid_feature_value", None
        row = {name: np.nan if values.get(name) is None else values[name] for name in SAFE_FEATURES}
        row.update(edge_id=edge, synthetic_time_of_day_s=end.hour * 3600 + end.minute * 60)
        required = {
            "length_m",
            "speed_limit_mps",
            "lane_count",
            "in_degree",
            "out_degree",
            "direction_sin",
            "direction_cos",
        }
        if self.registry["model_id"] not in ("persistence", "historical-median") and any(
            row[f] is None or pd.isna(row[f]) for f in required
        ):
            return "FALLBACK", "insufficient_static_coverage", row
        return "AVAILABLE", "ok", row

    def predict(self, request):
        return self.batch_predict([request])[0]

    def batch_predict(self, requests):
        results, groups = [], {}
        name = self.registry["model_id"]
        for i, request in enumerate(requests):
            status, reason, row = self.validate(request)
            response = {
                "status": status,
                "reason": reason,
                "speed_mps": None,
                "model_id": None,
                "model_version": MODEL_VERSION,
                "data_version": self.registry["data_version"],
            }
            results.append(response)
            if row is None:
                continue
            horizon = request["horizon_s"]
            if status == "FALLBACK" or horizon not in self.loaded:
                response.update(
                    status="FALLBACK",
                    model_id="persistence",
                    reason=reason if status == "FALLBACK" else "artifact_unavailable",
                    speed_mps=float(row["speed_mps"]),
                )
            else:
                groups.setdefault(horizon, []).append((i, row))
        for horizon, entries in groups.items():
            batch = pd.DataFrame([row for _, row in entries])
            try:
                values = self.loaded[horizon].predict(batch[features_for(name)])
            except Exception as exc:
                LOGGER.warning(
                    "forecast_predict_error horizon=%d error_type=%s", horizon, type(exc).__name__
                )
                values = np.full(len(entries), np.nan)
            for (i, row), value in zip(entries, values, strict=True):
                if np.isfinite(value):
                    results[i].update(speed_mps=float(max(0, value)), model_id=name)
                else:
                    results[i].update(
                        status="FALLBACK",
                        reason="prediction_failed",
                        model_id="persistence",
                        speed_mps=float(row["speed_mps"]),
                    )
        return results
