"""Trusted-local forecast model definitions shared by training and inference."""

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from services.ai_engine.dataset import FEATURES

MODEL_IDS = ("persistence", "historical-median", "ridge", "random-forest", "hist-gradient-boosting")


class Persistence(RegressorMixin, BaseEstimator):
    def fit(self, x, y):
        self.fitted_ = True
        return self

    def predict(self, x):
        return x["speed_mps"].to_numpy(dtype=float)


class HistoricMedian(RegressorMixin, BaseEstimator):
    def fit(self, x, y):
        train = x[["edge_id", "synthetic_time_of_day_s"]].copy()
        train["slot"] = train.synthetic_time_of_day_s // 900
        train["target"] = np.asarray(y, dtype=float)
        self.by_slot_ = train.groupby(["edge_id", "slot"])["target"].median()
        self.by_edge_ = train.groupby("edge_id")["target"].median()
        self.overall_ = float(train.target.median())
        return self

    def predict(self, x):
        keys = pd.MultiIndex.from_arrays([x.edge_id, x.synthetic_time_of_day_s // 900])
        site = self.by_slot_.reindex(keys).to_numpy()
        site_base = x.edge_id.map(self.by_edge_).to_numpy(dtype=float)
        return np.where(
            np.isnan(site), np.where(np.isnan(site_base), self.overall_, site_base), site
        )


def create_model(name: str, seed: int):
    if name == "persistence":
        return Persistence(), {"strategy": "latest valid closed interval"}
    if name == "historical-median":
        return HistoricMedian(), {"slot_s": 900, "fallback": "edge, then global train median"}
    if name == "ridge":
        parameters = {"alpha": 10.0}
        return make_pipeline(
            SimpleImputer(strategy="median", add_indicator=True, keep_empty_features=True),
            StandardScaler(),
            Ridge(**parameters),
        ), parameters
    if name == "random-forest":
        parameters = {
            "n_estimators": 28,
            "max_depth": 12,
            "min_samples_leaf": 20,
            "max_features": 0.65,
            "random_state": seed,
            "n_jobs": 2,
        }
        return RandomForestRegressor(**parameters), parameters
    if name == "hist-gradient-boosting":
        parameters = {
            "max_iter": 90,
            "max_leaf_nodes": 24,
            "min_samples_leaf": 40,
            "l2_regularization": 0.15,
            "learning_rate": 0.08,
            "random_state": seed,
            "early_stopping": False,
        }
        return HistGradientBoostingRegressor(**parameters), parameters
    raise ValueError(f"Unknown model: {name}")


def inputs(name: str, frame: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    if name == "persistence":
        return frame[["speed_mps"]]
    if name == "historical-median":
        return frame[["edge_id", "synthetic_time_of_day_s"]]
    if features != FEATURES:
        raise ValueError("Feature order mismatch.")
    return frame[features].astype(float)


def train_model(name: str, seed: int, frame: pd.DataFrame, features: list[str]):
    model, hyper = create_model(name, seed)
    model.fit(inputs(name, frame, features), frame["target_mps"].to_numpy(dtype=float))
    return model, hyper


def forecast(name: str, model, frame: pd.DataFrame, features: list[str]) -> np.ndarray:
    if frame.empty:
        return np.empty(0, dtype=float)
    prepared = inputs(name, frame, features)
    values = np.maximum(0, model.predict(prepared))
    if not np.isfinite(values).all():
        raise ValueError("Non-finite prediction on the common valid cohort.")
    return values
