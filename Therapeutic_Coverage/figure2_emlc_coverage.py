from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00_Shared"))
from common import ATC_NAMES, GRID, NAVY, TEXT_PRIMARY, TEXT_SECONDARY, clear_axes, BLUE

DATA = (
    ROOT
    / "revise"
    / "confidence_intervals"
    / "outputs"
    / "tables"
    / "emlc_coverage_full_with_ci.csv"
)
OUT = ROOT / "revise" / "figures_with_CI" / "Figure_2.png"

df = pd.read_csv(DATA)
df = df[df["atc_code"] != "ALL"].copy()
df = df.sort_values("coverage_pct", ascending=True)

fig, ax = plt.subplots(figsize=(12.5, 9.2))
y = range(len(df))
ax.barh(list(y), df["coverage_pct"], color=BLUE, height=0.62, zorder=3)

lower = df["coverage_pct"] - df["ci_low_pct"]
upper = df["ci_high_pct"] - df["coverage_pct"]
ax.errorbar(
    df["coverage_pct"],
    list(y),
    xerr=[lower, upper],
    fmt="none",
    ecolor="#333333",
    elinewidth=1.0,
    capsize=3,
    zorder=4,
)

for i, r in enumerate(df.itertuples()):
    ax.text(
        max(r.coverage_pct, r.ci_high_pct) + 1.5,
        i,
        f"{r.coverage_pct:.1f}% (95% CI {r.ci_low_pct:.1f}%-{r.ci_high_pct:.1f}%)",
        va="center",
        ha="left",
        fontsize=9.8,
        color=TEXT_PRIMARY,
        linespacing=1.05,
    )

ax.set_yticks(list(y))
ax.set_yticklabels(
    [
        f"{ATC_NAMES[r.atc_code]} (n={r.n_with_rct}/{r.n_medicines})"
        for r in df.itertuples()
    ],
    fontsize=11.9,
)
ax.set_xlim(0, 150)
ax.set_xticks(range(0, 101, 20))
ax.set_xticklabels([f"{t}%" for t in range(0, 101, 20)])
ax.xaxis.grid(True, color=GRID, linewidth=0.7, zorder=0)
ax.set_axisbelow(True)
clear_axes(ax)
ax.set_xlabel(
    "% of EMLc medicines in this group with at least one identified pediatric RCT",
    fontsize=12.5,
)
fig.tight_layout(rect=[0, 0.04, 1, 1])
fig.savefig(OUT, dpi=300, bbox_inches="tight")
plt.close(fig)
print(f"Wrote {OUT}")
