"""Step 3. The projection of Figure 8: wage x exp(-b x exposure), percentiles across occupations, ratios over their value at b = 0."""
import sys
import numpy as np, pandas as pd
from common import OUT, PRIVATE
from prep import exposure, persons, mean_wage, wpercentile

B_SOFT, B_ROBOT = 0.0011, 0.0028          # column 2 of Tables 8 and 4, divided by 100
E = exposure()


def ratios(wage, exp_, b, w=None, linear=False):
    x = wage * np.exp(-b * exp_)
    p = np.percentile(x, [10, 90, 99]) if linear else [wpercentile(x, q, w) for q in (10, 90, 99)]
    return p[1] / p[0], p[2] / p[1]


def project(wage, bs, weighted=False, linear=False, keep_unscored=False):
    t = pd.DataFrame({"wage": wage, "e": E.pct_ai, "w": E.lswt2010}).loc[E.index]
    if keep_unscored:
        t["e"] = t.e.fillna(0)
    n_unscored, n_nowage = int(t.e.isna().sum()), int((t.wage.isna() & t.e.notna()).sum())
    t = t.dropna(); w = t.w.to_numpy() if weighted else None
    r0 = ratios(t.wage.to_numpy(), t.e.to_numpy(), 0, w, linear)
    r = np.array([ratios(t.wage.to_numpy(), t.e.to_numpy(), b, w, linear) for b in bs]) / r0
    return r, len(t), n_unscored, n_nowage


def occ_wage(logs=False, weight="lswt", cells=False, **k):
    d = persons(2010, **k)
    if not cells:
        return mean_wage(d, ["occ"], logs, weight)
    c = mean_wage(d, ["occ", "IND1990"]).rename("wage").to_frame()
    c["w"] = d.groupby(["occ", "IND1990"]).lswt.sum()
    return (c.wage * c.w).groupby("occ").sum() / c.w.groupby("occ").sum()


VARIANTS = [
    ("PRIMARY", {}, {}),
    ("percentiles weighted by labor supply", {}, dict(weighted=True)),
    ("percentiles by linear interpolation", {}, dict(linear=True)),
    ("hours above 35, weeks above 40", dict(strict="above"), {}),
    ("hours above 35, 48 weeks or more", dict(strict="48"), {}),
    ("self-employed with a wage included", dict(selfemp=True), {}),
    ("mean of logs", dict(logs=True), {}),
    ("wages winsorized inside the full-time full-year sample", dict(winsor="ftfy"), {}),
    ("hourly wage winsorized, then times hours", dict(winsor="hourly"), {}),
    ("occupation means weighted by person weight alone", dict(weight="PERWT"), {}),
    ("occupation wage from its industry cells", dict(cells=True), {}),
    ("wages of all workers, not only full-time full-year", dict(all_workers=True), {}),
    ("ages 18 to 65", dict(ages=(18, 65)), {}),
    ("the other 2010 crosswalk", dict(cw="other"), {}),
    ("3 occupations with no score kept, no change in wage", {}, dict(keep_unscored=True)),
]


def fall(r):
    return 100 * (1 - r)


def verdict(a, b):
    return ("yes" if round(a) == 4 else "no") + "/" + ("yes" if round(b) == 9 else "no")


if __name__ == "__main__":
    only = sys.argv[1:] or None
    rows, base = [], None
    for name, k, kp in VARIANTS if not only else VARIANTS[:1]:
        w = base if (name != "PRIMARY" and not k) else occ_wage(**k)
        if name == "PRIMARY":
            base = w; w.rename("wage").to_csv(PRIVATE / "occ_wage_2010.csv")
            grid = np.round(np.arange(0, 0.0050001, 0.0001), 4)
            r, *_ = project(w, grid)
            pd.DataFrame({"coefficient": grid, "ratio_90_10": r[:, 0], "ratio_99_90": r[:, 1]}).to_csv(OUT / "figure8.csv", index=False, float_format="%.5f")
        r, n, u, nw = project(w, [B_SOFT, B_ROBOT], **kp)
        a, b = fall(r[0, 0]), fall(r[1, 0])
        rows.append((name, 4, round(a, 2), 9, round(b, 2), round(r[0, 0], 4), round(r[1, 0], 4), round(r[0, 1], 4), round(r[1, 1], 4), verdict(a, b), n, u, nw))
    T = pd.DataFrame(rows, columns=["reading", "paper_fall_software_pct", "our_fall_software_pct", "paper_fall_robots_pct", "our_fall_robots_pct", "ratio_90_10_software",
                                    "ratio_90_10_robots", "ratio_99_90_software", "ratio_99_90_robots", "rounds_software/robots", "occupations", "no_score", "no_wage"])
    if not only:
        T.to_csv(OUT / "projection.tsv", sep="\t", index=False)
    print(T.drop(columns=["paper_fall_software_pct", "paper_fall_robots_pct"]).to_string())
