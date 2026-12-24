"""Step 1. Read the extract once and keep persons aged 16 to 65, by year, as small arrays in the private folder.

Income goes to a separate file (income_<year>.npy), so that step 2, which chooses the weight and the crosswalk,
never opens a wage. No statistic of income is computed or printed here."""
import numpy as np, pandas as pd
from common import ipums_file, PRIVATE

KEEP = ["YEAR", "GQ", "PERWT", "SEX", "AGE", "RACE", "EDUC", "EDUCD", "EMPSTAT", "CLASSWKR", "CLASSWKRD", "OCC", "OCC1990",
        "IND1990", "WKSWORK1", "WKSWORK2", "UHRSWORK", "WORKEDYR", "INCWAGE"]
parts, inc, raw = {1980: [], 2010: []}, {1980: [], 2010: []}, {}
for ch in pd.read_csv(ipums_file(), usecols=KEEP, chunksize=1_000_000):
    for y, n in ch.YEAR.value_counts().items():
        raw[y] = raw.get(y, 0) + int(n)
    ch = ch[ch.AGE.between(16, 65)]
    for y in parts:
        s = ch[ch.YEAR == y]
        if len(s):
            inc[y].append(s.INCWAGE.to_numpy(np.int32))
            s = s.drop(columns=["INCWAGE", "YEAR"]).fillna(-1)
            parts[y].append(s.astype({c: (np.float32 if c == "PERWT" else np.int16) for c in s.columns}))
print("rows in the extract, by year:", raw)
for y in parts:
    d = pd.concat(parts[y], ignore_index=True)
    d.to_pickle(PRIVATE / f"persons_{y}.pkl")
    np.save(PRIVATE / f"income_{y}.npy", np.concatenate(inc[y]))
    print(y, "persons aged 16 to 65:", len(d), "sum of person weights:", round(float(d.PERWT.astype(float).sum())))
    for c in ["GQ", "WORKEDYR", "WKSWORK2", "CLASSWKR", "EMPSTAT"]:
        print("  ", c, d[c].value_counts().sort_index().to_dict())
    print("   WKSWORK1 max", d.WKSWORK1.max(), " UHRSWORK max", d.UHRSWORK.max())
