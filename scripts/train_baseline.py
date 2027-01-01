"""python scripts/train_baseline.py healthy.csv  ->  models/trained/baseline.json"""

import json
import sys
from pathlib import Path

import pandas as pd

from machineguard.anomaly import fit
from machineguard.data import validate

if len(sys.argv) != 2:
    sys.exit("Usage: python scripts/train_baseline.py healthy.csv")
frame, rejected = validate(pd.read_csv(sys.argv[1]))
out = Path(__file__).resolve().parents[1] / "models/trained/baseline.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(fit(frame), indent=2))
print(f"Saved {out} from {len(frame)} readings ({rejected} rejected)")
