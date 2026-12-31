"""Data sources and validation. Columns: t_s, voltage_v, current_a, power_w."""

import json

import numpy as np
import pandas as pd

COLUMNS = ["t_s", "voltage_v", "current_a", "power_w"]


def validate(frame: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Return (clean rows, number of rejected rows)."""
    missing = set(COLUMNS) - set(frame.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    numeric = frame[COLUMNS].apply(pd.to_numeric, errors="coerce")
    clean = numeric.replace([np.inf, -np.inf], np.nan).dropna()
    in_range = clean.voltage_v.between(0, 26) & (clean.current_a.abs() <= 3.2)
    clean = clean[in_range]
    return clean.reset_index(drop=True), len(frame) - len(clean)


def simulate(n: int = 512, fs: float = 100.0, fault: bool = False, seed: int = 0) -> pd.DataFrame:
    """SIMULATED readings for development. Not a physical motor model."""
    rng = np.random.default_rng(seed)
    t = np.arange(n) / fs
    current = 0.8 + 0.05 * np.sin(2 * np.pi * 5 * t) + rng.normal(0, 0.01, n)
    if fault:
        current += 0.5 + 0.2 * np.sin(2 * np.pi * 17 * t)
    voltage = 12.0 + rng.normal(0, 0.02, n)
    return pd.DataFrame(dict(zip(COLUMNS, [t, voltage, current, voltage * current])))


def parse_line(line: str) -> dict | None:
    """Parse one firmware JSON line; None if unusable."""
    try:
        raw = json.loads(line)
        return {
            "t_s": raw["ms"] / 1000,
            "voltage_v": float(raw["v"]),
            "current_a": float(raw["i_ma"]) / 1000,
            "power_w": float(raw["p_mw"]) / 1000,
        }
    except (ValueError, KeyError, TypeError):
        return None
