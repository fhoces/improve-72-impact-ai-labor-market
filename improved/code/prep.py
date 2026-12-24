"""Persons, weights and wages. One function per idea; every option of choices.md is an argument."""
import json
import numpy as np, pandas as pd
from common import author_dir, xwalk_dir, OUT, PRIVATE

INSTITUTION, UNPAID, WAGE_WORKER = 3, 29, 2
SPLIT_1980 = [9, 58, 175, 197, 269, 285, 413, 414, 494, 647, 814, 828, 849, 856]


def exposure():
    e = pd.read_csv(author_dir() / "exposure_by_occ1990dd_lswt2010.csv")
    e["occ1990dd"] = e.occ1990dd.astype(int)
    return e.set_index("occ1990dd")


def base_sample(d, ages=(16, 64)):
    """The sample that reproduces the author's lswt2010."""
    return d[d.AGE.between(*ages) & (d.GQ != INSTITUTION) & (d.CLASSWKRD != UNPAID) & (d.WKSWORK2 > 0)]


def weeks(d, year):
    if year == 1980:
        return d.WKSWORK1.to_numpy(float)
    return np.r_[np.nan, json.loads((OUT / "weeks2010.json").read_text())][d.WKSWORK2.to_numpy()]


def crosswalk(year, which="primary"):
    if year == 1980:
        m = pd.read_stata(xwalk_dir() / "occ1980_occ1990dd.dta").astype(int).set_index("occ").occ1990dd.to_dict()
        if which == "split":
            m.update({k: k for k in SPLIT_1980})
        return m
    if which == "other":
        m = pd.read_stata(xwalk_dir() / "occ2010_occ1990dd.dta").astype(int).set_index("occ").occ1990dd
        return m[m < 999].to_dict()
    return {int(k): v for k, v in json.loads((PRIVATE / "crosswalk2010.json").read_text()).items()}


def wpercentile(x, q, w=None):
    """Percentile as Stata's _pctile: first value whose cumulated weight exceeds q percent; mean of two at a tie."""
    x = np.asarray(x, float); w = np.ones(len(x)) if w is None else np.asarray(w, float)
    o = np.argsort(x, kind="stable"); x, w = x[o], w[o]
    c = np.cumsum(w); t = c[-1] * q / 100
    i = min(int(np.searchsorted(c, t * (1 - 1e-12), side="left")), len(x) - 1)
    if abs(c[i] - t) <= 1e-9 * c[-1] and i + 1 < len(x):
        return (x[i] + x[i + 1]) / 2
    return x[i]


def winsorize(x, lo=1, hi=99, w=None):
    a, b = wpercentile(x, lo, w), wpercentile(x, hi, w)
    return np.clip(x, a, b)


def persons(year, ages=(16, 64), cw="primary", selfemp=False, strict=None, winsor="earners", all_workers=False):
    """All workers of the year with occupation, labor-supply weight, and a weekly wage where the wage rules allow one."""
    d = pd.read_pickle(PRIVATE / f"persons_{year}.pkl")
    d["inc"] = np.load(PRIVATE / f"income_{year}.npy")
    d = base_sample(d, ages).copy()
    d["wk"] = weeks(d, year)
    d["lswt"] = d.PERWT.astype(float) * d.UHRSWORK / 35 * d.wk / 50
    d["occ"] = d.OCC.map(crosswalk(year, cw))
    inc = d.inc.to_numpy(float)
    assert inc.max() < 999998, "a missing code of income is left in the sample"
    if year == 1980:
        inc = np.where(inc == 75000, 1.5 * 75000, inc)
    earn = (inc > 0) & (d.UHRSWORK > 0).to_numpy()
    if not selfemp:
        earn &= (d.CLASSWKR == WAGE_WORKER).to_numpy()
    if strict is None:
        ftfy = (d.UHRSWORK >= 35) & (d.wk >= 40)
    elif strict == "above":
        ftfy = (d.UHRSWORK > 35) & (d.wk > 40)
    elif strict == "48":
        ftfy = (d.UHRSWORK > 35) & (d.WKSWORK2 >= 5)
    keep = earn if all_workers else earn & ftfy.to_numpy()
    wage = np.full(len(d), np.nan); pw = d.PERWT.to_numpy(float); h = d.UHRSWORK.to_numpy(float)
    wk = d.wk.to_numpy()
    base = keep if winsor == "ftfy" else earn
    if winsor == "hourly":
        wage[earn] = winsorize(inc[earn] / wk[earn] / h[earn], w=pw[earn]) * h[earn]
    else:
        wage[base] = winsorize(inc[base] / wk[base], w=pw[base])
    wage[~keep] = np.nan
    d["wage"] = wage
    return d[d.occ.notna()].astype({"occ": int})[["occ", "IND1990", "PERWT", "lswt", "wage"]]


def mean_wage(d, by, logs=False, weight="lswt"):
    """Mean weekly wage by group (of wages, or exp of the mean of logs)."""
    t = d[d.wage.notna() & (d[weight] > 0)]
    v = np.log(t.wage) if logs else t.wage
    k = [t[b] for b in by]
    m = (v * t[weight]).groupby(k).sum() / t[weight].groupby(k).sum()
    return np.exp(m) if logs else m
