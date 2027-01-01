import pytest

from machineguard import anomaly, history
from machineguard.data import simulate, validate


def test_baseline_separates_simulated_fault():
    model = anomaly.fit(simulate(n=2048, seed=1))
    assert anomaly.score(model, simulate(seed=2)) < anomaly.LIMIT
    assert anomaly.score(model, simulate(fault=True)) > anomaly.LIMIT


def test_short_data_and_missing_model(tmp_path):
    with pytest.raises(ValueError):
        anomaly.fit(simulate(n=100))
    assert anomaly.load(tmp_path / "none.json") is None


def test_history_round_trip(tmp_path):
    path = str(tmp_path / "h.db")
    history.save(path, "Simulation", "normal", "ok")
    history.save(path, "Simulation", "warning", "high")
    assert history.recent(path).state.tolist() == ["warning", "normal"]


def test_damaged_baseline_is_rejected():
    for bad in ({"version": 1, "window": anomaly.WINDOW}, []):
        with pytest.raises(ValueError):
            anomaly.score(bad, simulate())


def test_out_of_range_rows_are_rejected():
    frame = simulate()
    frame.loc[0, "current_a"] = 800.0
    frame.loc[1, "voltage_v"] = -1.0
    assert validate(frame)[1] == 2


@pytest.mark.parametrize("bad", [float("nan"), "text", None])
def test_damaged_baseline_values(bad):
    model = anomaly.fit(simulate(n=2048, seed=1))
    model["mean"][0] = bad
    with pytest.raises(ValueError):
        anomaly.score(model, simulate())


def test_corrupt_history_raises_clear_error(tmp_path):
    path = tmp_path / "bad.db"
    path.write_text("not a database " * 20)
    with pytest.raises(history.HistoryError):
        history.recent(str(path))
    with pytest.raises(history.HistoryError):
        history.save(str(path), "Simulation", "normal", "ok")
