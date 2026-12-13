"""Causal edge-minute windows and graph operators for Phase 03C."""

from collections import deque
from dataclasses import dataclass

import numpy as np
import pandas as pd

from services.ai_engine.dataset_v2 import DYNAMIC_FEATURES

WINDOWS = (10, 15, 30)
LEADS = (5, 15)


@dataclass
class Panel:
    run_id: str
    ticks: np.ndarray
    values: np.ndarray


def connected_edges(train, adjacency, size=64):
    """Grow the best-observed connected neighborhood using training observations."""
    neighbors = {}
    for source, target in adjacency[["edge_id", "next_edge_id"]].itertuples(index=False):
        neighbors.setdefault(source, set()).add(target)
        neighbors.setdefault(target, set()).add(source)
    counts = train.groupby("edge_id", observed=True).speed_mps.count().to_dict()
    order = sorted(neighbors, key=lambda edge: (-counts.get(edge, 0), edge))
    for root in order:
        pending = deque([root])
        seen = {root}
        selected = []
        while pending and len(selected) < size:
            edge = pending.popleft()
            selected.append(edge)
            ordered = sorted(neighbors[edge] - seen, key=lambda e: (-counts.get(e, 0), e))
            seen.update(ordered)
            pending.extend(ordered)
        if len(selected) == size:
            return sorted(selected)
    raise ValueError("No weakly connected component of the requested size.")


def operators(edges, adjacency, spatial):
    lookup = {edge: i for i, edge in enumerate(edges)}
    directed = np.eye(len(edges), dtype=np.float32)
    near = np.eye(len(edges), dtype=np.float32)
    for source, target in adjacency[["edge_id", "next_edge_id"]].itertuples(index=False):
        if source in lookup and target in lookup:
            directed[lookup[target], lookup[source]] = 1.0
    source_key, target_key = spatial.columns[:2]
    for source, target in spatial[[source_key, target_key]].itertuples(index=False):
        if source in lookup and target in lookup:
            near[lookup[target], lookup[source]] = 1.0
            near[lookup[source], lookup[target]] = 1.0
    stacks = np.stack((directed, directed.T, near))
    return stacks / stacks.sum(axis=-1, keepdims=True)


def panels(frame, edges):
    result = []
    for run_id, subset in frame.loc[frame.edge_id.isin(edges)].groupby("run_id", sort=True):
        first, last = subset.end_s.min(), subset.end_s.max()
        if first % 60 or last % 60:
            raise ValueError("Only complete minute intervals can enter sequence construction.")
        ticks = np.arange(first, last + 1, 60)
        index = pd.MultiIndex.from_product([ticks, edges], names=["end_s", "edge_id"])
        values = (
            subset.set_index(["end_s", "edge_id"])[list(DYNAMIC_FEATURES)]
            .reindex(index)
            .to_numpy(dtype=np.float32)
            .reshape(len(ticks), len(edges), -1)
        )
        result.append(Panel(run_id, ticks, values))
    return result


def normalizer(train):
    values = np.concatenate([p.values for p in train])
    mean = np.nanmean(values, axis=(0, 1))
    std = np.nanstd(values, axis=(0, 1))
    if not np.isfinite(mean).all():
        raise ValueError("Every dynamics channel requires training observations.")
    return mean, np.maximum(std, 1e-5)


def fill_history(values, mean, scale, imputation="mean", mask=True):
    observed = np.isfinite(values)
    normalized = (values - mean) / scale
    if imputation == "locf":
        previous = np.zeros_like(normalized[:, 0])
        normalized = normalized.copy()
        for step in range(normalized.shape[1]):
            previous = np.where(observed[:, step], normalized[:, step], previous)
            normalized[:, step] = previous
    else:
        normalized = np.where(observed, normalized, 0.0)
    indicator = observed if mask else np.zeros_like(observed)
    return np.concatenate((normalized, indicator), axis=-1).astype(np.float32)


def windows(runs, mean, scale, width, imputation="mean", mask=True):
    if width not in WINDOWS:
        raise ValueError("Unsupported window width.")
    x, y, origins = [], [], []
    for run in runs:
        v = run.values
        end = np.arange(max(WINDOWS) - 1, len(run.ticks) - min(LEADS))
        if not len(end):
            continue
        history = end[:, None] - np.arange(width - 1, -1, -1)
        labels = np.full((len(end), v.shape[1], len(LEADS)), np.nan, dtype=np.float32)
        for j, lead in enumerate(LEADS):
            valid = end + lead < len(run.ticks)
            labels[valid, :, j] = v[end[valid] + lead, :, 0]
        labels[~np.isfinite(v[end, :, 0])] = np.nan
        keep = np.isfinite(labels).any(axis=(1, 2))
        if keep.any():
            x.append(fill_history(v[history[keep]], mean, scale, imputation, mask))
            y.append(labels[keep])
            origins.extend((run.run_id, int(run.ticks[i])) for i in end[keep])
    if not x:
        raise ValueError("No windows with eligible exact-horizon labels.")
    return np.concatenate(x), np.concatenate(y), origins
