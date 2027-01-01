"""Record ESP8266 readings to CSV: python scripts/record_serial.py PORT out.csv"""

import csv
import sys
import time

import serial

from machineguard.data import COLUMNS, parse_line

if len(sys.argv) != 3:
    sys.exit("Usage: python scripts/record_serial.py PORT out.csv")
port, path = sys.argv[1:]
with serial.Serial(port, 115200, timeout=1) as device, open(path, "w", newline="") as out:
    writer = csv.DictWriter(out, COLUMNS)
    writer.writeheader()
    count, last_good = 0, time.monotonic()
    while count < 1000:
        line = device.readline().decode(errors="ignore")
        row = parse_line(line)
        if row:
            writer.writerow(row)
            count, last_good = count + 1, time.monotonic()
        elif time.monotonic() - last_good > 5:
            sys.exit(f"No valid reading for 5 s ({count} saved). Last line: {line.strip()!r}")
print(f"Saved {count} readings to {path}")
