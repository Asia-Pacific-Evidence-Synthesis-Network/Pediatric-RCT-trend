from __future__ import annotations
import sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00_Shared"))
from common import BLUE, GRID, TEXT_PRIMARY, TEXT_SECONDARY, clear_axes

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00_Shared"))
from shared.stats_utils import proportion_ci

SRC = (
    ROOT
    / "revise"
    / "Supplementary_Tables"
    / "Supplementary_Table_S6_EMLc_graded_coverage.xlsx"
)
OUT = ROOT / "revise" / "figures_with_CI" / "Figure_2_large_trials.png"
df = pd.read_excel(SRC, sheet_name="Table S6", skiprows=3).dropna(
    subset=["Medicine", "ATC group"]
)
df = df[~df.Medicine.astype(str).str.startswith("Note.")]
df["large"] = (
    pd.to_numeric(df["Trials with >=100 participants, n"], errors="coerce").fillna(0)
    >= 1
)
g = (
    df.groupby("ATC group")
    .agg(n=("Medicine", "size"), k=("large", "sum"))
    .reset_index()
)
g["pct"] = 100 * g.k / g.n
g[["ci_low", "ci_high", "method"]] = g.apply(
    lambda r: pd.Series(proportion_ci(int(r.k), int(r.n))), axis=1
)
g = g.sort_values("pct", ascending=True).reset_index(drop=True)
fig, ax = plt.subplots(figsize=(11.5, 7.4))
y = range(len(g))
ax.barh(list(y), g.pct, color=BLUE, height=0.64, zorder=3)
ax.errorbar(
    g.pct,
    list(y),
    xerr=[g.pct - 100 * g.ci_low, g.ci_high * 100 - g.pct],
    fmt="none",
    ecolor="#333333",
    elinewidth=1,
    capsize=2.6,
    zorder=4,
)
for i, r in enumerate(g.itertuples()):
    ax.text(
        max(r.pct, 100 * r.ci_high) + 1.2,
        i,
        f"{r.pct:.1f}% (95% CI {100*r.ci_low:.1f}%-{100*r.ci_high:.1f}%)",
        va="center",
        ha="left",
        fontsize=9.5,
        color=TEXT_PRIMARY,
        linespacing=1.0,
    )
ax.set_yticks(list(y))
ax.set_yticklabels(
    [f"{r._1} (n={int(r.k)}/{int(r.n)})" for r in g.itertuples()], fontsize=11.2
)
ax.set_xlim(0, 115)
ax.set_xticks(range(0, 101, 20))
ax.set_xticklabels([f"{t}%" for t in range(0, 101, 20)])
ax.xaxis.grid(True, color=GRID, linewidth=0.7, zorder=0)
ax.set_axisbelow(True)
clear_axes(ax)
ax.set_xlabel(
    "% of EMLc medicines with at least one supporting trial of ≥100 participants",
    fontsize=12.5,
)
fig.tight_layout()
fig.savefig(OUT, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Wrote", OUT)
print(g.to_string(index=False))
