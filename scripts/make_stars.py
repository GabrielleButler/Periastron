import sys
import pandas as pd

df = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "hyg.csv.gz", low_memory=False)
# only naked-eye stars and any star with a proper name, dropping the Sun and unknown distances for now

keep = ((df.mag < 6.5) | df.proper.notna()) & (df.dist > 0) & (df.dist < 100000)
cols = ["proper", "bf", "hip", "x", "y", "z", "absmag", "ci", "spect"]
df.loc[keep, cols].to_json("stars.json", orient="records")
print(f"Wrote {keep.sum()} stars to stars.json")
