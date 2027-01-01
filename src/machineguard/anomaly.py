"""Statistical baseline: how far is each window from healthy recordings?"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from .signals import features

WINDOW = 128
LIMIT = 6.0  # z-score; example value, tune on your own data


def windows(frame: pd.DataFrame) -> np.ndarray:
    rows = []
    for start in range(0, len(frame) - WINDOW + 1, WINDOW):
        part = frame.iloc[start : start + WINDOW]
        rows.append([v for c in ("current_a", "voltage_v") for v in features(part[c]).values()])
    if not rows:
        raise ValueError(f"Need at least {WINDOW} readings")
    return np.array(rows)


def fit(healthy: pd.DataFrame) -> dict:
    x = windows(healthy)
    if len(x) < 5:
        raise ValueError(f"Need at least {5 * WINDOW} healthy readings")
    mean = x.mean(axis=0)
    # Floor the spread so near-constant features do not explode the score
    std = np.maximum(x.std(axis=0), np.maximum(0.01 * np.abs(mean), 0.005))
    return {"version": 1, "window": WINDOW, "mean": mean.tolist(), "std": std.tolist()}


def score(model: dict, frame: pd.DataFrame) -> float:
    """Largest absolute z-score across all windows and features."""
    valid = isinstance(model, dict) and {"mean", "std"} <= model.keys()
    if not valid or model.get("version") != 1 or model.get("window") != WINDOW:
        raise ValueError("Incompatible baseline file; train it again")
    try:
        mean = np.array(model["mean"], dtype=float)
        std = np.array(model["std"], dtype=float)
    except (TypeError, ValueError) as error:
        raise ValueError("Damaged baseline file; train it again") from error
    shape = (8,)  # four features for each of two signals
    finite = np.isfinite(mean).all() and np.isfinite(std).all()
    usable = mean.shape == std.shape == shape and finite
    if not usable or (std <= 0).any():
        raise ValueError("Damaged baseline file; train it again")
    z = (windows(frame) - mean) / std
    return float(np.abs(z).max())


def load(path: Path) -> dict | None:
    """None means unavailable, which is not the same as healthy."""
    return json.loads(path.read_text()) if path.exists() else None
