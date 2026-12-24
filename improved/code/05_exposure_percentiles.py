"""Step 5, a check of the input file. From the author's raw scores of 964 O*NET occupations to the published percentiles by occ1990dd."""
import numpy as np, pandas as pd
from common import author_dir, OUT
from prep import exposure

E = exposure()
s = pd.read_stata(author_dir() / "final_df_out.dta")
o = pd.read_stata(author_dir() / "onet_to_occ1990dd.dta", convert_categoricals=False)
m = s.merge(o[["onetsoccode", "occ1990dd"]], on="onetsoccode"); m["occ1990dd"] = m.occ1990dd.astype(int)
rows = []
for t in ("ai", "software", "robot"):
    g = m.groupby("occ1990dd")[f"{t}_score"].mean()
    d = pd.DataFrame({"score": g, "w": E.lswt2010, "published": E[f"pct_{t}"]}).dropna().sort_values("score")
    c = 100 * d.w.cumsum() / d.w.sum()
    for name, p in (("top of the occupation's band, rounded up", np.ceil(c - 1e-9)), ("middle of the band", c - 50 * d.w / d.w.sum())):
        gap = (p - d.published).abs()
        rows.append((t, name, len(d), round(float(np.corrcoef(p, d.published)[0, 1]), 5), round(float(gap.median()), 2), round(float(gap.max()), 1), int((gap == 0).sum())))
T = pd.DataFrame(rows, columns=["technology", "percentile", "occupations", "correlation", "median_gap", "largest_gap", "exactly_equal"])
T.to_csv(OUT / "exposure_check.tsv", sep="\t", index=False); print(T.to_string())
