import numpy as np
import pytest

from machineguard.data import parse_line, simulate, validate
from machineguard.monitoring import Thresholds, assess
from machineguard.signals import rms, sampling_rate, spectrum


def test_rms_and_invalid_input():
    assert rms([3, -3]) == 3
    for bad in ([], [1, np.nan]):
        with pytest.raises(ValueError):
            rms(bad)


def test_spectrum_finds_frequency_and_amplitude():
    t = np.arange(1000) / 100
    f, a = spectrum(np.sin(2 * np.pi * 10 * t), sampling_rate(t))
    assert f[a.argmax()] == pytest.approx(10)
    assert a.max() == pytest.approx(1, rel=0.01)


def test_irregular_sampling_rejected():
    with pytest.raises(ValueError):
        sampling_rate([0, 1, 5, 6])


def test_validation_and_states():
    frame = simulate()
    frame.loc[0, "current_a"] = np.nan
    clean, rejected = validate(frame)
    assert rejected == 1
    assert assess(clean, Thresholds())[0] == "normal"
    assert assess(simulate(fault=True), Thresholds())[0] == "warning"
    assert assess(clean.iloc[:0], Thresholds())[0] == "unknown"


def test_parse_line():
    assert parse_line('{"ms":1000,"v":12,"i_ma":500,"p_mw":6000}')["current_a"] == 0.5
    assert parse_line("garbage") is None
    assert parse_line('{"error":"x"}') is None
