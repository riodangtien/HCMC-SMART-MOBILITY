"""Small causal PyTorch models and a conditional-LS ARIMA reference."""

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from services.ai_engine.advanced_sequence import LEADS


def available_arima(train, min_samples=40):
    result = []
    for edge in range(train[0].values.shape[1]):
        pairs = []
        for run in train:
            delta = np.diff(run.values[:, edge, 0])
            valid = np.isfinite(delta[:-1]) & np.isfinite(delta[1:])
            pairs.append(np.stack((delta[:-1][valid], delta[1:][valid]), axis=1))
        data = np.concatenate(pairs)
        outcome = {"status": "INELIGIBLE", "pairs": len(data)}
        if len(data) >= min_samples:
            design = np.column_stack([np.ones(len(data)), data[:, 0]])
            weights, _, rank, _ = np.linalg.lstsq(design, data[:, 1], rcond=None)
            if rank == 2:
                phi = float(np.clip(weights[1], -0.95, 0.95))
                drift = float(np.mean(data[:, 1] - phi * data[:, 0]))
                outcome.update(status="FITTED", phi=phi, drift=drift)
        result.append(outcome)
    return result


def arima_forecast(runs, coefficients, origins):
    by_id = {run.run_id: run for run in runs}
    forecast = np.full((len(origins), len(coefficients), len(LEADS)), np.nan)
    for pos, (run_id, end_s) in enumerate(origins):
        run = by_id[run_id]
        t = int((end_s - run.ticks[0]) // 60)
        for edge, fit in enumerate(coefficients):
            speeds = run.values[t - 3 : t + 1, edge, 0]
            if fit["status"] != "FITTED" or not np.isfinite(speeds).all():
                continue
            y, delta = float(speeds[-1]), float(speeds[-1] - speeds[-2])
            for step in range(1, max(LEADS) + 1):
                delta = fit["drift"] + fit["phi"] * delta
                y += delta
                if step in LEADS:
                    forecast[pos, edge, LEADS.index(step)] = max(0.0, y)
    return forecast


class EdgeLSTM(nn.Module):
    def __init__(self, hidden=16):
        super().__init__()
        self.lstm = nn.LSTM(6, hidden, batch_first=True)
        self.head = nn.Linear(hidden, len(LEADS))

    def forward(self, x):
        batch, steps, edges, channels = x.shape
        series = x.permute(0, 2, 1, 3).reshape(batch * edges, steps, channels)
        states, _ = self.lstm(series)
        return self.head(states[:, -1]).reshape(batch, edges, len(LEADS))


class EdgeSTGCN(nn.Module):
    """Directed normalized message passing between two causal temporal convolutions."""

    def __init__(self, matrices, hidden=16, graph="multirel"):
        super().__init__()
        self.register_buffer("operators", torch.as_tensor(matrices))
        self.t1 = nn.Conv1d(6, hidden, 3)
        self.relations = {"multirel": 3, "directed": 2, "temporal": 0}[graph]
        self.mix = nn.Linear(hidden * (1 + self.relations), hidden)
        self.t2 = nn.Conv1d(hidden, hidden, 3)
        self.head = nn.Linear(2 * hidden, len(LEADS))

    def forward(self, x):
        batch, steps, edges, channels = x.shape
        series = x.permute(0, 2, 3, 1).reshape(batch * edges, channels, steps)
        state = F.relu(self.t1(F.pad(series, (2, 0))))
        state = state.reshape(batch, edges, -1, steps).permute(0, 3, 1, 2)
        messages = [state]
        for relation in range(self.relations):
            messages.append(torch.einsum("ij,btjc->btic", self.operators[relation], state))
        state = F.relu(self.mix(torch.cat(messages, dim=-1)))
        state = state.permute(0, 2, 3, 1).reshape(batch * edges, -1, steps)
        state = F.relu(self.t2(F.pad(state, (2, 0))))
        summary = torch.cat((state[:, :, -1], state.mean(dim=-1)), dim=-1)
        return self.head(summary).reshape(batch, edges, len(LEADS))


def weighted_loss(prediction, label):
    keep = torch.isfinite(label)
    return (prediction[keep] - label[keep]).abs().sum(), int(keep.sum())


def output(model, x):
    model.eval()
    with torch.inference_mode():
        blocks = (model(torch.from_numpy(x[i : i + 16])).numpy() for i in range(0, len(x), 16))
        return np.concatenate(list(blocks))


def fit_neural(model, training, validation, seed, mean, scale, epochs=9):
    x, y = training[:2]
    vx, vy = validation[:2]
    normalized = torch.from_numpy((y - mean) / scale)
    validation_labels = torch.from_numpy((vy - mean) / scale)
    best, best_state, best_epoch = float("inf"), None, None
    history = []
    rng = np.random.default_rng(seed)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.004)
    for epoch in range(1, epochs + 1):
        model.train()
        losses, labels = 0.0, 0
        indices = rng.permutation(len(x))
        for i in range(0, len(x), 16):
            idx = indices[i : i + 16]
            optimizer.zero_grad()
            error, count = weighted_loss(model(torch.from_numpy(x[idx])), normalized[idx])
            (error / count).backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            losses += error.item()
            labels += count
        error, count = weighted_loss(torch.from_numpy(output(model, vx)), validation_labels)
        val = error.item() / count
        history.append(
            {
                "epoch": epoch,
                "train_l1_normalized": losses / labels,
                "validation_l1_normalized": val,
            }
        )
        if val < best - 1e-6:
            best, best_epoch = val, epoch
            best_state = {
                name: tensor.detach().clone() for name, tensor in model.state_dict().items()
            }
        if epoch - best_epoch >= 3:
            break
    model.load_state_dict(best_state)
    return history, best_epoch
