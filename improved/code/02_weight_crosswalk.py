"""Step 2. Reproduce the author's labor-supply weight lswt2010, with no income read.

The first list of formulas is compared first; then the six week values of the 2010 intervals are solved from the author's 341 values.
Codes missing from the author's O*NET file are given to the occupation whose weight they complete."""
import itertools, json
import numpy as np, pandas as pd
from common import author_dir, xwalk_dir, OUT, PRIVATE
from prep import exposure, base_sample

L = exposure().lswt2010
o = pd.read_stata(author_dir() / "onet_to_occ1990dd.dta", convert_categoricals=False)
assert o.groupby("occ").occ1990dd.nunique().max() == 1
own = {int(k): int(v) for k, v in o.groupby("occ").occ1990dd.first().items()}
other = pd.read_stata(xwalk_dir() / "occ2010_occ1990dd.dta").astype(int).set_index("occ").occ1990dd.to_dict()
raw = pd.read_pickle(PRIVATE / "persons_2010.pkl"); raw = raw[raw.WKSWORK2 > 0]
MID = [7, 20, 33, 43.5, 48.5, 51]
rows = []


def fit(d, m, hours, wk, per, label):
    x = (d.PERWT.astype(float) * hours(d.UHRSWORK) * (np.r_[0, wk][d.WKSWORK2.to_numpy()] / per if wk else 1))
    s = x.groupby(d.OCC.map(m)).sum().reindex(L.index); r = np.log(s / L).dropna()
    rows.append((label, len(r), r.abs().median(), r.abs().max(), s.corr(L), s.sum() / L.sum()))


H = {"min(hours/35,1)": lambda h: np.minimum(h / 35, 1), "min(hours/40,1)": lambda h: np.minimum(h / 40, 1),
     "hours/35": lambda h: h / 35, "hours/40": lambda h: h / 40, "1 or 0.5": lambda h: np.where(h >= 35, 1, .5)}
a65 = raw[raw.AGE.between(18, 65)]
for (hn, h), (wn, wk, per) in itertools.product(H.items(), [("", None, 1), (" x weeks/50", MID, 50), (" x weeks/52", MID, 52)]):
    fit(a65, own, h, wk, per, f"ages 18-65, all persons: {hn}{wn}")
fit(a65, other, H["hours/35"], MID, 50, "ages 18-65, all persons: hours/35 x weeks/50 with the other crosswalk")
b = base_sample(raw)
fit(b, own, H["hours/35"], MID, 50, "ages 16-64, no institutions, no unpaid family workers: hours/35 x weeks/50, midpoints")


def solve(m, good):
    S = (b.PERWT.astype(float) * b.UHRSWORK / 35 / 50).groupby([b.OCC.map(m), b.WKSWORK2]).sum().unstack(fill_value=0).reindex(L.index).fillna(0)
    M = S.loc[good].to_numpy() / L.loc[good].to_numpy()[:, None]
    for _ in range(12):                                   # occupations that lack a code are set aside, not forced
        v = np.linalg.lstsq(M, np.ones(len(M)), rcond=None)[0]
        res = np.abs(M @ v - 1); k = res <= max(5 * np.median(res), 1e-7)
        if k.all():
            break
        M = M[k]
    return v, L - pd.Series(S.to_numpy() @ v, L.index), len(M)


start = [c for c in L.index if c in set(own.values())]
v, gap, n = solve(own, start)
miss = b[~b.OCC.isin(own) & (b.OCC < 9800)]                # 9800 and above: armed forces, in no occupation of the author's file
fte = (miss.PERWT * miss.UHRSWORK / 35 * np.r_[0, v][miss.WKSWORK2.to_numpy()] / 50).groupby(miss.OCC).sum()
full = dict(own); placed = []
for c, f in fte.items():
    t = (np.log((gap[gap > 0] / f)).abs()).sort_values()
    full[int(c)] = int(t.index[0]); placed.append((int(c), int(t.index[0]), t.iloc[0], t.iloc[1] if len(t) > 1 else np.nan))
v, gap, n = solve(full, list(L.index))
(OUT / "weeks2010.json").write_text(json.dumps([float(z) for z in v]))
(PRIVATE / "crosswalk2010.json").write_text(json.dumps(full))
fit(b, own, H["hours/35"], list(v), 50, "the same, week values solved, the 476 codes of the author's link file only")
fit(b, full, H["hours/35"], list(v), 50, "the same, week values solved, the 11 codes it lacks placed (PRIMARY)")
T = pd.DataFrame(rows, columns=["formula", "occupations", "median_abs_log_gap", "largest_abs_log_gap", "correlation", "sum_over_the_published_sum"])
T.to_csv(OUT / "weight_fit.tsv", sep="\t", index=False, float_format="%.7g")
pd.DataFrame(placed, columns=["census_code_2010", "occ1990dd", "log_gap", "log_gap_of_the_next_best"]).to_csv(OUT / "codes_placed.tsv", sep="\t", index=False, float_format="%.2g")
print(T.to_string()); print("weeks", np.round(v, 5), "occupations used", n)
print(pd.DataFrame(placed).to_string())
