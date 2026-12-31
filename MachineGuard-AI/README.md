# MachineGuard AI
**Know Your Machine Before It Fails.**
Edge AI for Real-Time Industrial Machine Fault Detection & Health Monitoring (project goal).

## Status
| Feature | State |
|---|---|
| Validation, RMS, FFT, features, threshold health check | Implemented, tested |
| Dashboard with simulation and CSV upload | Implemented |
| ESP8266 firmware and serial recorder | Written, **not tested on hardware** |
| Statistical anomaly baseline, saved health history | Implemented, tested |
| Live streaming, fault-type classification | Not implemented |

```mermaid
flowchart LR
  A[INA219] --> B[ESP8266] -->|JSON over USB| C[CSV recorder] --> D[Validation] --> E[RMS / FFT] --> G[Dashboard]
  S[Simulation] --> D
  D --> F[Threshold rules] --> G
```

## Run
```bash
python -m venv .venv
source .venv/bin/activate   # PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
streamlit run dashboard/app.py
pytest
```

## Hardware
| INA219 | NodeMCU |
|---|---|
| VCC | 3V3 |
| GND | GND |
| SDA | D2 |
| SCL | D1 |

Connect VIN+ and VIN- in series with the positive supply line of a **DC** load, with common ground.
The INA219 is for up to 26 V DC (typical breakout: about 3.2 A). **Never connect it to mains.**

Flash with `cd firmware/esp8266 && pio run -t upload`, then
`python scripts/record_serial.py COM3 run.csv` and upload `run.csv` in the dashboard.

## Limitations
Electrical readings are not vibration readings and cannot identify every mechanical fault.
The 100 Hz target limits the spectrum to below 50 Hz; the sensor's averaging further affects it.
Default thresholds are examples and need calibration.

## Team
Arjun Pandey (Project Lead), Aman Gupta (Dashboard), Vinay Kumar Mahto (ML, FFT, RMS,
feature engineering), Ayush Upadhyay (Applications and impact).

## Anomaly baseline
Record a healthy run (at least 640 readings), then `python scripts/train_baseline.py healthy.csv`.
Run commands from the repository root. See [methodology](docs/methodology.md) and
[troubleshooting](docs/troubleshooting.md).
