"""Tests on made-up data only. Each rule is checked against a value worked out by hand, then an error is planted and the test must notice it.
Run: python3 tests/test_improvement.py   (no census data and no author's file needed)"""
import importlib, json, os, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parent.parent
T = Path(tempfile.mkdtemp())
for v in ("WEBB_DIR", "XWALK_DIR", "OUT_DIR", "PRIVATE_DIR"):
    (T / v).mkdir(); os.environ[v] = str(T / v)
sys.path.insert(0, str(ROOT / "code")); sys.dont_write_bytecode = True
rng = np.random.default_rng(7); n_ok = 0


def check(name, ok):
    global n_ok
    print(("passed  " if ok else "FAILED  ") + name); n_ok += bool(ok)
    if not ok:
        sys.exit(1)


# ---- a made-up author: 40 occupations, one census code missing from the link file, one with no score
WK = [8.0, 21.0, 33.0, 42.0, 48.0, 52.0]
codes = np.arange(10, 410, 10); occ = np.arange(4, 44); missing = codes[25]
N = 60000
p = pd.DataFrame({"GQ": 1, "PERWT": rng.integers(20, 200, N).astype(float), "AGE": rng.integers(16, 66, N), "CLASSWKR": 2, "CLASSWKRD": 22, "OCC": rng.choice(codes, N, p=np.r_[np.arange(1, 41)] / 820),
                  "IND1990": rng.choice([100, 200, 300, 500, 700], N), "WKSWORK1": -1, "WKSWORK2": rng.integers(0, 7, N), "UHRSWORK": rng.integers(10, 60, N)})
p.loc[rng.random(N) < .03, "GQ"] = 3; p.loc[rng.random(N) < .03, "CLASSWKRD"] = 29
p.loc[rng.random(N) < .1, ["CLASSWKR", "CLASSWKRD"]] = [1, 13]
inc = rng.integers(0, 90000, N)
in_ = p.AGE.between(16, 64) & (p.GQ != 3) & (p.CLASSWKRD != 29) & (p.WKSWORK2 > 0)
wk = np.r_[0, WK][p.WKSWORK2]; L = (p.PERWT * p.UHRSWORK / 35 * wk / 50)[in_].groupby(p.OCC[in_]).sum()
e = pd.DataFrame({"occ1990dd": occ, "occ1990dd_title": "x", "lswt2010": L.to_numpy(), "pct_software": rng.integers(1, 101, 40), "pct_robot": rng.integers(1, 101, 40), "pct_ai": rng.integers(1, 101, 40).astype(float)})
e.loc[3, ["pct_software", "pct_robot", "pct_ai"]] = np.nan
e.to_csv(T / "WEBB_DIR/exposure_by_occ1990dd_lswt2010.csv", index=False)
k = codes != missing
pd.DataFrame({"occ": codes[k].astype(float), "occ1990dd": occ[k].astype(float), "onetsoccode": "x"}).to_stata(T / "WEBB_DIR/onet_to_occ1990dd.dta")
pd.DataFrame({"occ": codes, "occ1990dd": occ.astype(float)}).to_stata(T / "XWALK_DIR/occ2010_occ1990dd.dta")
p.to_pickle(T / "PRIVATE_DIR/persons_2010.pkl"); np.save(T / "PRIVATE_DIR/income_2010.npy", inc)


def step2():
    subprocess.run([sys.executable, str(ROOT / "code/02_weight_crosswalk.py")], check=True, stdout=subprocess.DEVNULL)
    f = pd.read_csv(T / "OUT_DIR/weight_fit.tsv", sep="\t").iloc[-1]
    return json.loads((T / "OUT_DIR/weeks2010.json").read_text()), json.loads((T / "PRIVATE_DIR/crosswalk2010.json").read_text()), f


w, cw, f = step2()
check("step 2 finds the six week values", np.allclose(w, WK, atol=1e-6))
check("step 2 places the missing census code in the right occupation", cw[str(missing)] == occ[25])
q = p.copy(); q.loc[q.AGE < 25, "PERWT"] *= 1.5; q.to_pickle(T / "PRIVATE_DIR/persons_2010.pkl"); _, _, bad = step2()
check("planted error, wrong person weights for the young: the fit is no longer exact", f.largest_abs_log_gap < 1e-6 < 1e-3 < bad.largest_abs_log_gap)
p.to_pickle(T / "PRIVATE_DIR/persons_2010.pkl"); step2()

import prep
fig = importlib.import_module("03_figure8"); reg = importlib.import_module("04_regressions")
check("percentile, odd list", prep.wpercentile([1, 2, 3, 4, 5], 50) == 3)
check("percentile, mean of two at a tie", prep.wpercentile(np.arange(1, 11), 10) == 1.5)
check("percentile, weights act as copies", prep.wpercentile([1, 2, 3], 50, [1, 1, 5]) == prep.wpercentile([1, 2, 3, 3, 3, 3, 3], 50))

# ---- wages by a second route
def by_hand(drop=()):
    m = in_ if "sample" not in drop else (p.WKSWORK2 > 0)
    earn = m & (inc > 0) & ((p.CLASSWKR == 2) | ("self" in drop)); v = pd.Series(inc / np.where(wk > 0, wk, np.nan), p.index)
    z = pd.DataFrame({"v": v[earn], "w": p.PERWT[earn]}).sort_values("v"); c = z.w.cumsum() / z.w.sum()
    v = v.clip(z.v[c >= .01].iloc[0], z.v[c >= .99].iloc[0]) if "wins" not in drop else v
    g = earn & (wk >= 40) & ((p.UHRSWORK >= 35) | ("hours" in drop)); l = p.PERWT * p.UHRSWORK * wk
    return ((v * l)[g].groupby(p.OCC[g]).sum() / l[g].groupby(p.OCC[g]).sum()).to_numpy()


ours = prep.mean_wage(prep.persons(2010), ["occ"]).to_numpy()
check("occupation wages equal a second calculation", np.allclose(ours, by_hand()))
for d in ("sample", "self", "wins", "hours"):
    check(f"planted error, rule '{d}' forgotten: wages differ", not np.allclose(ours, by_hand((d,)), rtol=1e-4))

# ---- projection
fig.E = pd.DataFrame({"pct_ai": 50.0, "lswt2010": 1.0}, index=np.arange(101)); wage = pd.Series(np.exp(np.arange(101) / 50), index=np.arange(101))
r, *_ = fig.project(wage, [0, .003]); check("same exposure for all: no change in either ratio", np.allclose(r, 1))
fig.E["pct_ai"] = np.arange(101.0)          # log wage and exposure both rise by one step: the 80 steps from p10 to p90 lose 80 x b
r, *_ = fig.project(wage, [0, .003]); check("known answer, 90:10 falls by exp(-80 b)", np.allclose(r[1], [np.exp(-.24), np.exp(-.027)]))
r, *_ = fig.project(wage, [-.003]); check("planted error, sign of the coefficient: the 90:10 ratio rises", r[0, 0] > 1)
check("rule: 4.4 and 8.6 pass, 1.4 and 9.0 do not", fig.verdict(4.4, 8.6) == "yes/yes" and fig.verdict(1.4, 9.0) == "no/yes")

# ---- merges, against plain loops that look every value up by its code (added by the second checker)
ex_ = {i: float((37 * i * i) % 101) for i in range(101)}; w_ = {i: float(np.exp(((53 * i) % 101) / 40)) for i in range(101)}
fig.E = pd.DataFrame({"pct_ai": pd.Series(ex_), "lswt2010": 1.0}); order = rng.permutation(101)
r, *_ = fig.project(pd.Series([w_[i] for i in order], index=order), [.003])


def loop_ratio(exposure_of):
    q = lambda b: (lambda v: (v[90] / v[10], v[99] / v[90]))(sorted(w_[i] * np.exp(-b * exposure_of(i)) for i in range(101)))     # 101 values: the 91st, 11th and 100th
    return np.array(q(.003)) / np.array(q(0))


check("projection: each wage meets the exposure of its own occupation", np.allclose(r[0], loop_ratio(lambda i: ex_[i])))
check("planted error, exposure moved by one occupation: the ratios differ", not np.allclose(r[0], loop_ratio(lambda i: ex_[(i - 1) % 101])))

p80 = p.copy(); p80["WKSWORK1"] = np.r_[0, 10, 20, 30, 45, 48, 52][p80.WKSWORK2]; p80["OCC"] = p80.OCC // 10          # 1980 codes 1 to 40; codes 1 and 2 are one occupation
inc80 = rng.integers(0, 75001, N); inc80[rng.random(N) < .01] = 75000; map80 = {k: k + 3 for k in range(1, 41)}; map80[1] = 5
p80.to_pickle(T / "PRIVATE_DIR/persons_1980.pkl"); np.save(T / "PRIVATE_DIR/income_1980.npy", inc80)
pd.DataFrame({"occ": list(map80), "occ1990dd": [float(v) for v in map80.values()]}).to_stata(T / "XWALK_DIR/occ1980_occ1990dd.dta")


def loop_cells(d, income, week, occ_of):
    v = income / np.where(week > 0, week, np.nan); earn = in_ & (income > 0) & (d.CLASSWKR == 2)
    z = pd.DataFrame({"v": v[earn], "w": d.PERWT[earn]}).sort_values("v"); c = z.w.cumsum() / z.w.sum(); lo, hi = z.v[c >= .01].iloc[0], z.v[c >= .99].iloc[0]
    num, den, tot = {}, {}, {}
    for ok, e_, o_, i_, l_, h_, k_, v_ in zip(in_, earn, d.OCC, d.IND1990, d.PERWT * d.UHRSWORK * week / 1750, d.UHRSWORK, week, v):
        if ok:
            key = occ_of[o_], i_; tot[key] = tot.get(key, 0) + l_
            if e_ and h_ >= 35 and k_ >= 40:
                num[key] = num.get(key, 0) + l_ * min(max(v_, lo), hi); den[key] = den.get(key, 0) + l_
    return {k: (num[k] / den[k], tot[k]) for k in num}


A = loop_cells(p80, np.where(inc80 == 75000, 112500, inc80).astype(float), p80.WKSWORK1.to_numpy(float), map80); B = loop_cells(p, inc.astype(float), wk, dict(zip(codes, occ)))
own = e.set_index("occ1990dd"); hand = {k: (100 * np.log(B[k][0] / A[k][0]), (A[k][1] + B[k][1]) / 2, own.pct_software[k[0]], own.pct_robot[k[0]]) for k in A if k in B and own.pct_ai.notna()[k[0]]}
c = reg.cells().set_index(["occ", "IND1990"])[["dlog", "w", "pct_software", "pct_robot"]]
check("cells: 1980 and 2010 joined on occupation and industry, with the exposure of the occupation", len(c) == len(hand) and all(np.allclose(c.loc[k], hand[k]) for k in hand))

# ---- regression against statsmodels with one dummy per industry
import statsmodels.api as sm
g = rng.integers(0, 30, 900); x = rng.uniform(1, 100, 900); y = 5 * g - .2 * x + rng.normal(0, 20, 900) + rng.normal(0, 10, 30)[g] * x / 50; ww = rng.uniform(.1, 9, 900)
X = np.column_stack([x, pd.get_dummies(g).to_numpy(float)]); m = sm.WLS(y, X, weights=ww).fit(cov_type="cluster", cov_kwds={"groups": g}, use_t=True)
b, se, ar2, G = reg.ols(y, x, g, ww, True); K = X.shape[1]; scale = np.sqrt((900 - K) / (900 - 2))   # effects nested in clusters are not counted
check("regression: slope, clustered error and adjusted R2 equal statsmodels", np.allclose([b, se, ar2], [m.params[0], m.bse[0] * scale, m.rsquared_adj]))
check("planted error, industry effects left out: slope differs", abs(reg.ols(y, x, g, ww, False)[0] - b) > 1e-3)
print(n_ok, "tests passed")
