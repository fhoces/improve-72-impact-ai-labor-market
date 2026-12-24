"""Step 4. Columns 1 and 2 of Table 8 (software, all industries) and Table 4 (robots, manufacturing), then the projection with our estimates."""
import numpy as np, pandas as pd
from common import OUT, PRIVATE
from prep import exposure, persons, mean_wage, winsorize
import importlib
fig = importlib.import_module("03_figure8")
E = exposure()
PAPER = {("software", 1): (-0.13, 0.01, 0.008, 18975), ("software", 2): (-0.11, 0.01, 0.064, 18975),
         ("robot", 1): (-0.29, 0.02, 0.042, 6708), ("robot", 2): (-0.28, 0.02, 0.094, 6708)}


def ols(y, x, g, w, fe):
    """Weighted least squares of y on x; industry effects absorbed when fe; errors clustered by industry (g)."""
    w = w / w.mean(); n = len(y); codes, u = pd.factorize(g); G = len(u); sw = np.bincount(codes, w)
    m = lambda v: (np.bincount(codes, w * v) / sw)[codes] if fe else np.average(v, weights=w)
    yt, xt = y - m(y), x - m(x)
    sxx = (w * xt * xt).sum(); b = (w * xt * yt).sum() / sxx; e = yt - b * xt
    s = np.bincount(codes, w * xt * e)
    k = 2                                         # slope and constant; effects nested in the clusters are not counted
    se = np.sqrt((s ** 2).sum() * G / (G - 1) * (n - 1) / (n - k)) / sxx
    tss = (w * (y - np.average(y, weights=w)) ** 2).sum(); r2 = 1 - (w * e * e).sum() / tss
    p = (G if fe else 1) + 1
    return b, se, 1 - (1 - r2) * (n - 1) / (n - p), G


def cells(cw80="primary", cw10="primary", logs=False, **k):
    out = []
    for y, cw in ((1980, cw80), (2010, cw10)):
        d = persons(y, cw=cw, **k); d = d[(d.IND1990 > 0) & (d.IND1990 < 940)]
        c = mean_wage(d, ["occ", "IND1990"], logs).rename(f"wage{y}").to_frame()
        c[f"w{y}"] = d.groupby(["occ", "IND1990"]).lswt.sum()
        out.append(c)
    c = out[0].join(out[1], how="inner").reset_index()
    c["dlog"] = 100 * (np.log(c.wage2010) - np.log(c.wage1980)); c["w"] = (c.w1980 + c.w2010) / 2
    return c.join(E[["pct_software", "pct_robot"]], on="occ").dropna()


def table(c, weights=True, winsor_all=False):
    res = {}
    for tech in ("software", "robot"):
        s = c.copy()
        if winsor_all:
            s["dlog"] = winsorize(s.dlog.to_numpy())
        if tech == "robot":
            s = s[s.IND1990.between(100, 392)]
        y = s.dlog.to_numpy() if winsor_all else winsorize(s.dlog.to_numpy())
        w = s.w.to_numpy() if weights else np.ones(len(s))
        for col, fe in ((1, False), (2, True)):
            res[tech, col] = (*ols(y, s["pct_" + tech].to_numpy(float), s.IND1990.to_numpy(), w, fe), len(s))
    return res


VARIANTS = [
    ("PRIMARY", {}, {}), ("no weights", {}, dict(weights=False)),
    ("1980: 14 codes kept apart", dict(cw80="split"), {}),
    ("hours above 35, weeks above 40", dict(strict="above"), {}),
    ("self-employed with a wage included", dict(selfemp=True), {}),
    ("mean of logs", dict(logs=True), {}),
    ("wages winsorized inside the full-time full-year sample", dict(winsor="ftfy"), {}),
    ("hourly wage winsorized, then times hours", dict(winsor="hourly"), {}),
    ("ages 18 to 65", dict(ages=(18, 65)), {}),
    ("the other 2010 crosswalk", dict(cw10="other"), {}),
    ("outcome winsorized before manufacturing is selected", {}, dict(winsor_all=True)),
]

if __name__ == "__main__":
    rows, base, est = [], None, {}
    for name, k, kt in VARIANTS:
        c = base if (name != "PRIMARY" and not k) else cells(**k)
        if name == "PRIMARY":
            base = c; c.to_pickle(PRIVATE / "cells.pkl")
        for (tech, col), (b, se, r2, G, n) in table(c, **kt).items():
            pb, ps, pr, pn = PAPER[tech, col]
            rows.append((name, "Table 8" if tech == "software" else "Table 4", tech, col, pb, round(b, 4), ps, round(se, 4), pr, round(r2, 4), pn, n, G,
                         "yes" if round(b, 2) == pb else "no"))
            if name == "PRIMARY" and col == 2:
                est[tech] = b
    T = pd.DataFrame(rows, columns="reading table technology column paper_coef our_coef paper_se our_se paper_adj_r2 our_adj_r2 paper_cells our_cells industries coef_rounds".split())
    T.to_csv(OUT / "tables.csv", index=False)
    print(T[T.column == 2].drop(columns=["column", "technology"]).to_string()); print(T[(T.column == 1) & (T.reading == "PRIMARY")].to_string())
    w = pd.read_csv(PRIVATE / "occ_wage_2010.csv", index_col="occ").wage
    bs = [-est["software"] / 100, -est["robot"] / 100]
    r, n, *_ = fig.project(w, bs)
    P = pd.DataFrame({"technology": ["software", "robots"], "our_estimate_over_100": np.round(bs, 5), "paper_fall_pct": [4, 9], "our_fall_pct": np.round(100 * (1 - r[:, 0]), 2),
                      "ratio_90_10": np.round(r[:, 0], 4), "ratio_99_90": np.round(r[:, 1], 4)})
    P.to_csv(OUT / "projection_own_estimates.tsv", sep="\t", index=False); print(P.to_string())
