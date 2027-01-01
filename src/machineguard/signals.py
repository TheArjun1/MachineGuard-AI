"""RMS, FFT and time-domain features."""

import numpy as np


def _check(x) -> np.ndarray:
    a = np.asarray(x, dtype=float)
    if a.ndim != 1 or a.size < 2 or not np.isfinite(a).all():
        raise ValueError("Need a 1-D signal of at least 2 finite samples")
    return a


def rms(x) -> float:
    return float(np.sqrt(np.mean(_check(x) ** 2)))


def sampling_rate(t, tolerance: float = 0.2) -> float:
    """Estimate Hz; reject irregular timestamps because FFT needs uniform sampling."""
    d = np.diff(_check(t))
    step = np.median(d)
    if step <= 0 or np.any(np.abs(d - step) > tolerance * step):
        raise ValueError("Timestamps are not uniformly spaced")
    return float(1 / step)


def spectrum(x, fs: float) -> tuple[np.ndarray, np.ndarray]:
    """One-sided, Hann-windowed amplitude spectrum with the mean removed."""
    a = _check(x)
    if fs <= 0:
        raise ValueError("Sampling rate must be positive")
    w = np.hanning(a.size)
    amp = np.abs(np.fft.rfft((a - a.mean()) * w)) * 2 / w.sum()
    return np.fft.rfftfreq(a.size, 1 / fs), amp


def features(x) -> dict[str, float]:
    a = _check(x)
    return {
        "mean": float(a.mean()),
        "std": float(a.std()),
        "rms": rms(a),
        "peak_to_peak": float(np.ptp(a)),
    }
