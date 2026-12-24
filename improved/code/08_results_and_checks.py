"""Step 8. The paper's numbers beside ours (results.tsv) and the list of checks (checks.txt)."""
import pandas as pd
from common import OUT
rd = lambda f: pd.read_csv(OUT / f, sep="\t")
P, T, O, I, W, X = rd("projection.tsv"), pd.read_csv(OUT / "tables.csv"), rd("projection_own_estimates.tsv"), rd("independent_check.tsv").set_index("item").value, rd("weight_fit.tsv"), rd("exposure_check.tsv")
F = pd.read_csv(OUT / "figure8.csv")
R = []
for r in P.itertuples():
    for t, pa, o in (("software", 4, r.our_fall_software_pct), ("robots", 9, r.our_fall_robots_pct)):
        R.append(("Figure 8", r.reading, f"fall in 90:10, percent, at the {t} coefficient of the paper", pa, o, "yes" if round(o) == pa else "no"))
for r in O.itertuples():
    R.append(("Figure 8", "PRIMARY with our own estimate of the coefficient", f"fall in 90:10, percent, {r.technology} ({r.our_estimate_over_100:.5f})", r.paper_fall_pct, r.our_fall_pct, "yes" if round(r.our_fall_pct) == r.paper_fall_pct else "no"))
for r in T.itertuples():
    R.append((r.table, r.reading, f"coefficient on {r.technology} exposure, column {r.column}", r.paper_coef, r.our_coef, r.coef_rounds))
pd.DataFrame(R, columns=["output", "reading", "number", "paper", "ours", "rounds_to_the_printed_number"]).to_csv(OUT / "results.tsv", sep="\t", index=False)

c, p = [], P.iloc[0]
def add(name, ok, detail): c.append(f"{'PASSED' if ok else 'MISSED':7} {name}: {detail}")
w = W.iloc[-1]
add("the author's 2010 labor-supply weight, 341 occupations", w.largest_abs_log_gap < 1e-6, f"largest gap {w.largest_abs_log_gap:.1e} (in logs)")
cp = rd("codes_placed.tsv")
add("census codes missing from the author's O*NET file", cp.log_gap.max() < 1e-6, f"{len(cp)} codes, each completes one occupation")
for r in X[X.percentile == "middle of the band"].itertuples():
    add(f"the author's {r.technology} percentiles from the raw scores", r.correlation > .99, f"correlation {r.correlation:.4f}, median gap {r.median_gap} points, not exact")
add("both ratios are 1 at a coefficient of 0", bool((F.iloc[0, 1:] == 1).all()), "1 and 1")
add("90:10 falls", F.ratio_90_10.iloc[-1] < 1, f"{F.ratio_90_10.iloc[-1]:.3f} at 0.005")
add("99:90 rises at the two marked coefficients", min(p.ratio_99_90_software, p.ratio_99_90_robots) > 1, f"{p.ratio_99_90_software} and {p.ratio_99_90_robots}; last at or below 1 at {F[F.ratio_99_90 <= 1].coefficient.max()}")
add("MAIN: fall in 90:10 at the software coefficient rounds to 4", round(p.our_fall_software_pct) == 4, f"{p.our_fall_software_pct}")
add("MAIN: fall in 90:10 at the robot coefficient rounds to 9", round(p.our_fall_robots_pct) == 9, f"{p.our_fall_robots_pct}")
for r in T[T.reading == "PRIMARY"].itertuples():
    add(f"{r.table}, column {r.column}, coefficient", r.coef_rounds == "yes", f"{r.our_coef} ({r.our_se}) against {r.paper_coef} ({r.paper_se})")
    add(f"{r.table}, column {r.column}, adjusted R2", round(r.our_adj_r2, 3) == r.paper_adj_r2, f"{r.our_adj_r2} against {r.paper_adj_r2}")
    if r.column == 2:
        add(f"{r.table}, cells", r.our_cells == r.paper_cells, f"{r.our_cells} against {r.paper_cells} (counts guided the choice of the 1980 crosswalk, so not independent)")
pr = T[(T.reading == "PRIMARY") & (T.column == 2)].set_index("technology"); nw = T[(T.reading == "no weights") & (T.column == 2)].set_index("technology")
pairs = [(p.our_fall_software_pct, I.fall_90_10_software_pct, 2), (p.our_fall_robots_pct, I.fall_90_10_robots_pct, 2)]
for t in ("software", "robot"):
    for d, s in ((pr, "weighted"), (nw, "no_weights")):
        pairs += [(d.our_coef[t], I[f"{t}_{s}_coef"], 4), (d.our_se[t], I[f"{t}_{s}_se"], 4), (d.our_adj_r2[t], I[f"{t}_{s}_adj_r2"], 4), (d.our_cells[t], I[f"{t}_{s}_cells"], 0)]
add("second program in R from the raw extract gives the same numbers", all(abs(a - b) <= .51 * 10 ** -k for a, b, k in pairs), f"{len(pairs)} pairs compared")
(OUT / "checks.txt").write_text("\n".join(c) + "\n"); print("\n".join(c))
