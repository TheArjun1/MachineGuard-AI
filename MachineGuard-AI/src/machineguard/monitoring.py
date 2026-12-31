"""Transparent threshold rules. This is not an AI prediction."""

from dataclasses import dataclass

import pandas as pd

from .signals import rms


@dataclass(frozen=True)
class Thresholds:
    """Example defaults only: set these from your own healthy-machine data."""

    current_warning_a: float = 1.0
    current_critical_a: float = 1.5
    voltage_min_v: float = 11.0

    def __post_init__(self):
        if not 0 < self.current_warning_a < self.current_critical_a:
            raise ValueError("Require 0 < warning < critical")


def assess(frame: pd.DataFrame, limits: Thresholds) -> tuple[str, list[str]]:
    """State is normal, warning, critical or unknown."""
    if len(frame) < 2:
        return "unknown", ["Not enough valid readings."]
    current, voltage = rms(frame.current_a), float(frame.voltage_v.mean())
    state, notes = "normal", []
    if current >= limits.current_critical_a:
        state = "critical"
        notes.append(f"RMS current {current:.2f} A is at or above the critical limit.")
    elif current >= limits.current_warning_a:
        state = "warning"
        notes.append(f"RMS current {current:.2f} A is at or above the warning limit.")
    if voltage < limits.voltage_min_v:
        state = "warning" if state == "normal" else state
        notes.append(f"Mean voltage {voltage:.2f} V is below the minimum.")
    return state, notes or ["All configured limits are satisfied."]
