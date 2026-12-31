# Troubleshooting
- `INA219 not found`: check 3V3, GND, SDA=D2, SCL=D1.
- No serial data: check the port, 115200 baud, and close other serial monitors.
- Spectrum unavailable: timestamps are irregular; check for dropped readings.
- Anomaly check unavailable: run `python scripts/train_baseline.py healthy.csv`.
