"""Streamlit dashboard."""

from pathlib import Path

import pandas as pd
import streamlit as st

from machineguard import anomaly, history
from machineguard.data import simulate, validate
from machineguard.monitoring import Thresholds, assess
from machineguard.signals import features, sampling_rate, spectrum

ROOT = Path(__file__).resolve().parents[1]
HISTORY = str(ROOT / "history.db")

st.set_page_config(page_title="MachineGuard AI", layout="wide")
st.title("MachineGuard AI")
st.caption("Know your machine before it fails.")

with st.sidebar:
    source = st.radio("Data source", ["Simulation", "CSV upload"])
    fault = source == "Simulation" and st.toggle("Simulate overload")
    warn = st.number_input("Warning current (A)", 0.01, 3.0, 1.0)
    crit = st.number_input("Critical current (A)", 0.02, 3.2, 1.5)
    vmin = st.number_input("Minimum voltage (V)", 0.0, 26.0, 11.0)

try:
    if source == "Simulation":
        st.warning("SIMULATION: these readings do not come from hardware.")
        raw = simulate(fault=fault)
    else:
        upload = st.file_uploader("CSV with t_s, voltage_v, current_a, power_w", type="csv")
        if upload is None:
            st.info("Upload a recording to analyse it.")
            st.stop()
        raw = pd.read_csv(upload)
    frame, rejected = validate(raw)
    state, notes = assess(frame, Thresholds(warn, crit, vmin))
except ValueError as error:
    st.error(str(error))
    st.stop()

show = {"normal": st.success, "warning": st.warning, "critical": st.error, "unknown": st.info}
show[state](f"Health: {state.upper()}. " + " ".join(notes))
st.caption("Rule-based threshold check. No trained ML model is installed.")
if len(frame) < 2:
    st.stop()

model: dict | None
try:
    if source == "Simulation":
        model = anomaly.fit(simulate(n=2048, seed=1))
    else:
        model = anomaly.load(ROOT / "models/trained/baseline.json")
    if model is None:
        st.info("Anomaly check unavailable: train a baseline from a healthy recording.")
    else:
        z = anomaly.score(model, frame)
        verdict = "Unusual" if z > anomaly.LIMIT else "Consistent with"
        st.write(f"{verdict} the healthy baseline (max z-score {z:.1f}, limit {anomaly.LIMIT}).")
except ValueError as error:
    st.info(f"Anomaly check unavailable: {error}")

if st.button("Save result to history"):
    try:
        history.save(HISTORY, source, state, " ".join(notes))
        st.success("Saved.")
    except history.HistoryError as error:
        st.error(f"Could not save history: {error}")

last = frame.iloc[-1]
for col, label, value in zip(
    st.columns(4),
    ["Voltage (V)", "Current (A)", "Power (W)", "Rejected rows"],
    [f"{last.voltage_v:.2f}", f"{last.current_a:.3f}", f"{last.power_w:.2f}", str(rejected)],
):
    col.metric(label, value)

trend, freq, stats, events = st.tabs(["Signals", "Frequency spectrum", "Features", "History"])
with trend:
    for column, label in [("current_a", "Current (A)"), ("voltage_v", "Voltage (V)")]:
        st.line_chart(frame, x="t_s", y=column, x_label="Time (s)", y_label=label, color="#00D9FF")
    st.download_button("Download CSV", frame.to_csv(index=False), "readings.csv")
with freq:
    try:
        fs = sampling_rate(frame.t_s)
        f, amp = spectrum(frame.current_a, fs)
        st.line_chart(pd.DataFrame({"Hz": f, "A": amp}), x="Hz", y="A", color="#3B82F6")
        st.caption(f"Sampled at {fs:.1f} Hz; content above {fs / 2:.1f} Hz cannot be resolved.")
    except ValueError as error:
        st.info(f"Spectrum unavailable: {error}")
with stats:
    st.dataframe(pd.DataFrame({c: features(frame[c]) for c in ["current_a", "voltage_v"]}))
with events:
    try:
        st.dataframe(history.recent(HISTORY), hide_index=True)
    except history.HistoryError as error:
        st.error(f"History unavailable: {error}")
