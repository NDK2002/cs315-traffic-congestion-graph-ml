"""Shared causal feature/label construction for the multi-rain and METR-LA datasets."""
from __future__ import annotations

import numpy as np
import pandas as pd

HORIZONS = {"y_t15": 1, "y_t30": 2, "y_t60": 4}


def traffic_class(ratio):
    ratio = np.asarray(ratio)
    return np.where(np.isfinite(ratio), np.where(ratio < .3, 2, np.where(ratio < .6, 1, 0)), np.nan)


def add_history_and_targets(frame: pd.DataFrame, observed_ratio=None) -> pd.DataFrame:
    """Keep the complete grid; missing measurements never become ground truth."""
    frame = frame.sort_values(["timestamp", "node_id"]).reset_index(drop=True)
    speed = frame.groupby("node_id", sort=False)["speed_kmh"]
    for lag in (1, 2, 4):
        frame[f"speed_lag{lag}"] = speed.shift(lag)
    frame["speed_delta1"] = frame["speed_kmh"] - frame["speed_lag1"]
    frame["_label"] = traffic_class(frame["speed_ratio"] if observed_ratio is None else observed_ratio)
    for target, steps in HORIZONS.items():
        frame[target] = frame.groupby("node_id", sort=False)["_label"].shift(-steps)
    # Only boundary timestamps are removed, never an interior timestamp.
    times = frame["timestamp"].drop_duplicates().to_numpy()
    frame = frame[frame["timestamp"].isin(times[4:-4])].drop(columns="_label")
    return frame.reset_index(drop=True)


def add_clock(frame: pd.DataFrame, clock: pd.DatetimeIndex) -> None:
    minutes = clock.hour * 60 + clock.minute
    frame["hour_sin"] = np.sin(2 * np.pi * minutes / 1440)
    frame["hour_cos"] = np.cos(2 * np.pi * minutes / 1440)
    peak = ((minutes >= 390) & (minutes < 540)) | ((minutes >= 990) & (minutes < 1140))
    frame["time_slot"] = np.where((minutes < 360) | (minutes >= 1320), 0, np.where(peak, 2, 1))
    frame["is_weekend"] = (clock.dayofweek >= 5).astype(int)


def upstream_features(speeds: np.ndarray, ratios: np.ndarray, adjacency: np.ndarray):
    """A[u,v] means u -> v. Only the current observation is used."""
    links = adjacency > 0
    np.fill_diagonal(links, False)
    minimum = np.empty_like(speeds)
    counts = np.empty_like(speeds)
    for v in range(speeds.shape[1]):
        incoming = np.flatnonzero(links[:, v])
        minimum[:, v] = speeds[:, incoming].min(axis=1) if len(incoming) else speeds[:, v]
        counts[:, v] = (ratios[:, incoming] < .3).sum(axis=1) if len(incoming) else 0
    return minimum, counts
