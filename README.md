<div align="center">

# ⚙️ MachineGuard AI

### Know Your Machine Before It Fails.

Machine health monitoring from electrical measurements, signal processing and statistical anomaly detection.

![Python](https://img.shields.io/badge/Python-3.10%2B-3B82F6)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-00D9FF)
![Status](https://img.shields.io/badge/Status-Prototype-F59E0B)

[Quick start](#-quick-start) · [Architecture](#-architecture) · [Hardware](#-hardware-and-safety) · [Limitations](#-limitations)

</div>

> **Project status:** the software runs with simulated data or CSV files. The ESP8266 firmware and serial recorder are written but **not yet validated on physical hardware**.

## 🔍 Overview

A change in how a machine draws current can be an early sign that something needs attention. MachineGuard AI turns voltage, current and power readings into signal features, a health state and a comparison with healthy behaviour.

The long-term goal is **Edge AI for Real-Time Industrial Machine Fault Detection & Health Monitoring**. Today's prototype analyses recorded or simulated data on your computer.

| Term | Question it answers | In this project |
|---|---|---|
| Condition monitoring | Are the readings within limits? | Yes |
| Anomaly detection | Do they differ from a healthy baseline? | Yes |
| Fault diagnosis | Which component failed, and why? | No |

## ✨ Capabilities

| Capability | What it does | Status |
|---|---|---|
| Data validation | Rejects missing, non-numeric and out-of-range rows | ✅ Implemented |
| RMS and FFT | Summarises magnitude and frequency content | ✅ Implemented |
| Feature extraction | Mean, standard deviation, RMS, peak-to-peak | ✅ Implemented |
| Threshold checks | Configurable current and voltage limits | ✅ Implemented |
| Anomaly baseline | Scores distance from healthy recordings | ✅ Implemented |
| Simulation and CSV upload | Two dashboard data sources | ✅ Implemented |
| Health history | Saves results to local SQLite | ✅ Implemented |
| ESP8266 firmware | Sends readings as JSON over USB | 🧪 Hardware untested |
| Serial recorder | Writes device readings to CSV | 🧪 Hardware untested |
| Live streaming | Continuous monitoring in the dashboard | ⬜ Not implemented |
| Fault classification | Names specific fault types | ⬜ Not implemented |

## 🏗 Architecture

```mermaid
flowchart LR
  subgraph Device["Device (untested on hardware)"]
    I[INA219] --> N[ESP8266]
  end
  N -->|JSON over USB| R[Serial recorder] --> C[(CSV file)]
  subgraph App["Python application"]
    V[Validation] --> A[RMS, FFT, features]
    V --> T[Threshold rules]
    V --> B[Anomaly baseline]
  end
  C --> V
  S[Simulation] --> V
  A --> D[Dashboard]
  T --> D
  B --> D
  D -->|Save button| H[(Health history)]
  H --> D
  classDef core fill:#0D1420,stroke:#00D9FF,color:#F8FAFC
  class I,N,R,C,V,A,T,B,S,D,H core
```

## 🔄 Processing pipeline

| Stage | Input | Output and role |
|---|---|---|
| 1. Acquisition | INA219 measurements | JSON lines, targeting 100 Hz |
| 2. Serial recording | JSON lines | CSV file of 1000 readings |
| 3. Data input | CSV upload or simulation | Table of readings |
| 4. Validation | Table | Clean rows and a rejected-row count |
| 5. Signal preparation | Current signal | Mean removed, Hann window applied for FFT |
| 6. RMS | Current samples | Value used by the threshold rules |
| 7. FFT | Uniformly sampled current | One-sided amplitude spectrum |
| 8. Features | Current and voltage | Statistics per signal |
| 9. Baseline scoring | 128-sample windows | Largest z-score against healthy data |
| 10. Health evaluation | RMS current, mean voltage | State and explanation |
| 11. History | Result you choose to save | Timestamped SQLite record |
| 12. Visualisation | All results | Metrics, charts and messages |

## 🧰 Technology

| Area | Tools |
|---|---|
| Language | Python 3.10+, C++ (Arduino) |
| Dashboard | Streamlit |
| Signal processing and data | NumPy, pandas, SQLite |
| Hardware | ESP8266 NodeMCU, INA219 |
| Firmware and serial | PlatformIO, Adafruit INA219, pyserial |
| Quality | pytest, Ruff, GitHub Actions |

## 📁 Project structure

```text
MachineGuard-AI/
├── src/machineguard/
│   ├── data.py          # sources, parsing, validation
│   ├── signals.py       # RMS, FFT, features
│   ├── monitoring.py    # threshold rules
│   ├── anomaly.py       # healthy baseline
│   └── history.py       # SQLite events
├── dashboard/app.py     # Streamlit interface
├── firmware/esp8266/    # PlatformIO project
├── scripts/             # record_serial.py, train_baseline.py
├── tests/               # automated tests
├── docs/                # methodology, troubleshooting
├── models/trained/      # local baseline file (ignored by Git)
├── .github/             # workflows and templates
├── pyproject.toml
└── requirements.txt
```

## 🚀 Quick start

You need Python 3.10 or newer and Git. No hardware is needed for simulation.

```bash
git clone https://github.com/TheArjun1/MachineGuard-AI.git
cd MachineGuard-AI
python -m venv .venv
```

Activate the environment on Linux or macOS:

```bash
source .venv/bin/activate
```

Or in Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Then install, launch and test:

```bash
pip install -r requirements-dev.txt
streamlit run dashboard/app.py
pytest
```

## 📊 Dashboard guide

1. Choose **Simulation** or **CSV upload** in the sidebar. In simulation, **Simulate overload** raises the current.
2. Set the warning current, critical current and minimum voltage.
3. Read the health state, anomaly result, latest values and rejected-row count.
4. Explore the **Signals**, **Frequency spectrum**, **Features** and **History** tabs.
5. Use **Save result to history** to keep a result, or **Download CSV** in Signals to export the data.

A CSV file needs these columns:

| Column | Unit | Accepted range |
|---|---|---|
| `t_s` | seconds | numeric |
| `voltage_v` | volts | 0 to 26 |
| `current_a` | amperes | -3.2 to 3.2 |
| `power_w` | watts | numeric |

## 🔌 Hardware and safety

You need an ESP8266 NodeMCU, an INA219 breakout, a USB data cable, and a DC load with a suitable supply.

**Sensor wiring (I²C)**

| INA219 | NodeMCU |
|---|---|
| VCC | 3V3 |
| GND | GND |
| SDA | D2 |
| SCL | D1 |

**Load wiring:** connect VIN+ and VIN- in series with the positive supply line of the DC load, with a common ground.

> [!WARNING]
> **Never connect the INA219 to mains electricity.** It is for DC, up to 26 V. A typical breakout handles about 3.2 A, but check your board and shunt rating. Disconnect power before changing wiring, use suitable protection such as a fuse, and get supervision if you are unsure.

## 📡 Firmware and serial recording

With PlatformIO installed, upload the firmware:

```bash
cd firmware/esp8266
pio run -t upload
```

Return to the repository root and record:

```bash
cd ../..
python scripts/record_serial.py COM3 run.csv
```

`COM3` is an example Windows port; use your own (for example `/dev/ttyUSB0` on Linux). The recorder collects 1000 readings, stops if none are valid for 5 seconds, and overwrites an existing output file. Upload `run.csv` in the dashboard.

## 🩺 Anomaly baseline

A baseline describes how **your** machine behaves when healthy.

1. Record it under normal operating conditions.
2. Collect at least 640 readings and save them as `healthy.csv`.
3. Train the baseline:

```bash
python scripts/train_baseline.py healthy.csv
```

The script splits the data into non-overlapping 128-sample windows and computes four features each for current and voltage. It stores their means and spreads in `models/trained/baseline.json`.

Each new window gets a z-score per feature, `z = (value - mean) / spread`, with a minimum spread to avoid division by near zero. A largest absolute score above 6 is reported as unusual.

A baseline recorded from a faulty machine or a narrow range of loads gives misleading results. CSV analysis needs at least 128 readings. Simulation mode uses its own simulated baseline.

## 📐 Methodology

**RMS** measures the effective magnitude of a signal:

$$RMS = \sqrt{\frac{1}{N}\sum_{i=1}^{N}x_i^2}$$

Here $N$ is the number of samples and $x_i$ is sample $i$.

**FFT** shows which frequencies are present. The highest frequency that can be represented is the Nyquist frequency:

$$f_N = \frac{f_s}{2}$$

At the 100 Hz target sampling rate $f_s$, $f_N$ is 50 Hz. Faster content can alias into lower frequencies. Usable detail also depends on timing stability, sensor averaging and signal quality. Irregular timestamps disable the spectrum.

Time-domain features are computed. Separate frequency-domain features are not yet extracted.

## 🚦 Health states

| State | Rule (default) |
|---|---|
| Normal | All limits satisfied |
| Warning | RMS current at least 1.0 A, or mean voltage below 11.0 V |
| Critical | RMS current at least 1.5 A |
| Unknown | Fewer than 2 valid readings |

These defaults are **examples**. Calibrate them for your machine and load. A threshold warning and an anomaly result are separate indicators, and neither is a fault diagnosis.

## ⚠️ Limitations

- INA219 readings are electrical, not vibration, measurements and cannot reveal every mechanical fault.
- The spectrum is limited to below 50 Hz at the target rate, and sensor averaging affects it.
- Thresholds and the anomaly limit need calibration.
- No accuracy has been measured on real machines.
- Firmware and serial recording are not hardware-validated.
- There is no live streaming or fault-type classification.

## 🧪 Testing

Run `pytest`. The tests cover RMS, FFT peak and amplitude, validation, line parsing, health states, baseline behaviour on simulated data, history storage and dashboard startup.

They do **not** verify the firmware, serial communication, sensor accuracy or fault detection on real machines.

## 🛠 Troubleshooting

| Problem | What to try |
|---|---|
| PowerShell blocks activation | `Set-ExecutionPolicy -Scope Process RemoteSigned` |
| `ModuleNotFoundError` | Activate `.venv` and reinstall the requirements |
| Streamlit does not start | Run `python -m streamlit run dashboard/app.py` |
| CSV error or rejected rows | Check column names, units and ranges |
| No serial data | Check the port and cable; close other serial monitors |
| `INA219 not found` | Check 3V3, GND, SDA and SCL |
| Baseline training fails | Supply at least 640 valid readings |
| File not found | Run commands from the repository root |

More help: [troubleshooting guide](docs/troubleshooting.md).

## 🗺 Roadmap

All items below are **planned**:

- [ ] Validate on physical hardware
- [ ] Improve acquisition reliability
- [ ] Add live streaming
- [ ] Evaluate anomaly detection on real recordings
- [ ] Calibrate machine-specific thresholds
- [ ] Explore vibration or other sensors
- [ ] Add fault classification once labelled data exists
- [ ] Improve analytics and reporting

## 👥 Team

| Member | Responsibility |
|---|---|
| Arjun Pandey | Project Lead |
| Aman Gupta | Dashboard |
| Vinay Kumar Mahto | ML, FFT, RMS, feature engineering |
| Ayush Upadhyay | Applications and impact |

## 🤝 Contributing

Fork the repository, create a branch, make a focused change, run `pytest`, `ruff check .`, `mypy src scripts dashboard` and `ruff format --check .`, then open a pull request. See [CONTRIBUTING.md](CONTRIBUTING.md).

## 📚 Documentation

- [Methodology](docs/methodology.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Security policy](SECURITY.md)
- [Changelog](CHANGELOG.md)

## 📄 License

No license file has been added yet. Until the team chooses one, reuse rights are not granted.

---

<div align="center">

**MachineGuard AI** aims to make machine health monitoring more accessible: measure, analyse, understand.

</div>
