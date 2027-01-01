# Methodology
1. Rows with missing or non-numeric values are rejected.
2. Features per 128-sample window: mean, standard deviation, RMS, peak-to-peak (current, voltage).
3. The baseline stores mean and spread of those features from healthy recordings.
4. The score is the largest absolute z-score. Above 6 is reported as unusual.

This detects deviation, not fault type. No accuracy has been measured on real machines.
To evaluate, record separate healthy and faulty runs and count false alarms and misses.
