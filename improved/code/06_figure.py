"""Step 6. Draw our version of Figure 8 from out/figure8.csv and out/projection.tsv."""
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import OUT
f = pd.read_csv(OUT / "figure8.csv"); p = pd.read_csv(OUT / "projection.tsv", sep="\t").iloc[0]
A, B = "#1f5fa8", "#b5541c"
fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=160)
ax.plot(f.coefficient, f.ratio_90_10, color=A, lw=2); ax.plot(f.coefficient, f.ratio_99_90, color=B, lw=2)
ax.text(.00505, f.ratio_90_10.iloc[-1], "90:10", color=A, va="center"); ax.text(.00505, f.ratio_99_90.iloc[-1], "99:90", color=B, va="center")
for x, lab, t, r in ((.0011, "software", .96, p.ratio_90_10_software), (.0028, "robots", .91, p.ratio_90_10_robots)):
    ax.axvline(x, color="#999999", lw=.8, ls="--"); ax.text(x, 1.064, lab, ha="center", color="#555555", fontsize=9)
    ax.plot([x], [t], "D", color="black", ms=6, mfc="none"); ax.plot([x], [r], "o", color=A, ms=6)
    ax.annotate(f"paper {t:.2f}", (x, t), xytext=(6, -11), textcoords="offset points", fontsize=8); ax.annotate(f"ours {r:.3f}", (x, r), xytext=(6, 5), textcoords="offset points", fontsize=8, color=A)
ax.set(xlim=(0, .0055), ylim=(.88, 1.075), xlabel="Coefficient on AI exposure (sign flipped)", ylabel="Wage ratio, 2010 = 1")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(OUT / "figure8.png")
