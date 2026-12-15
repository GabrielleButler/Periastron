import json
import sys
import numpy as np
import pandas as pd

failed = 0
def check(name, ok):
    global failed
    failed += not ok
    print("PASS" if ok else "FAIL", name)

df = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "hyg.csv", low_memory=False)
cols = ["proper", "bf", "hip", "x", "y", "z", "absmag", "ci", "spect"]
missing = set(cols + ["id", "mag", "dist"]) - set(df.columns)
check(f"all columns present (missing: {missing or 'none'})", not missing)
if missing:
    sys.exit(1)

check(f"full catalog loaded ({len(df)} rows, expect over 100,000)", len(df) > 100_000)
check("no duplicate ids", df.id.is_unique)

keep = ((df.mag < 6.5) | df.proper.notna()) & (df.dist > 0) & (df.dist < 100000)
good = df[keep]
r = np.sqrt(good.x**2 + good.y**2 + good.z**2)
check("x, y, z agree with dist", np.allclose(r, good.dist, rtol=0.01))

for name, pc in [("Sirius", 2.64), ("Vega", 7.68)]:
    d = good.loc[good.proper == name, "dist"]
    check(f"{name} is about {pc} pc away", len(d) == 1 and abs(d.iloc[0] - pc) < 0.1)

with open("stars.json") as f:
    out = json.load(f)
check(f"stars.json has {len(out)} stars, expected {len(good)}", len(out) == len(good))
check("stars.json has every field", bool(out) and all(set(cols) <= set(s) for s in out))
print("All checks passed" if not failed else f"{failed} check(s) failed")
sys.exit(1 if failed else 0)