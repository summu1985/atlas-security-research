"""Compare released v0.2 results with independently regenerated outputs."""
import argparse
import csv
import json
import math
from pathlib import Path

CSVS = ("runs.csv", "summary.csv", "paired_effects.csv",
        "sensitivity.csv", "detection_lag.csv")
EXPECTED_ROWS = {"runs.csv": 600, "summary.csv": 20,
                 "sensitivity.csv": 12, "detection_lag.csv": 8}

def equal_cell(a, b):
    if a == b:
        return True
    try:
        return math.isclose(float(a), float(b), rel_tol=1e-10, abs_tol=1e-12)
    except (ValueError, TypeError):
        return False

def compare(a, b):
    for name in CSVS:
        with (a / name).open(newline="") as af, (b / name).open(newline="") as bf:
            ar, br = csv.reader(af), csv.reader(bf)
            ah, bh = next(ar), next(br)
            assert ah == bh, f"{name}: columns differ"
            av, bv = list(ar), list(br)
            assert len(av) == len(bv), f"{name}: row count differs"
            if name in EXPECTED_ROWS:
                assert len(av) == EXPECTED_ROWS[name], f"{name}: unexpected v0.2 row count"
            for i, (x, y) in enumerate(zip(av, bv), 2):
                assert len(x) == len(y) == len(ah), f"{name}:{i}: row width differs"
                for key, v, w in zip(ah, x, y):
                    assert equal_cell(v, w), f"{name}:{i}:{key}: {v!r} != {w!r}"
            print(f"PASS {name}: {len(av)} rows")
    assert json.loads((a / "config.json").read_text()) == json.loads(
        (b / "config.json").read_text()), "configuration differs"
    print("PASS config.json: identical")
    print("All six reference outputs match.")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("reference", type=Path)
    p.add_argument("regenerated", type=Path)
    args = p.parse_args()
    compare(args.reference, args.regenerated)
