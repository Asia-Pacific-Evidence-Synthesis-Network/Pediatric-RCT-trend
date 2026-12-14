from __future__ import annotations
import sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00_Shared"))
from common import ATC_NAMES, GRID, TEXT_PRIMARY, clear_axes, BLUE

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00_Shared"))
from shared.stats_utils import proportion_ci

DATA = ROOT / "revise" / "EMLc_core_list_sensitivity_by_ATC.csv"
OUT = ROOT / "revise" / "figures_with_CI" / "Figure_S9.png"
df = pd.read_csv(DATA)
df[["ci_low", "ci_high", "ci_method"]] = df.apply(
    lambda r: pd.Series(proportion_ci(int(r.covered), int(r.N))), axis=1
)
df = df.sort_values("pct", ascending=True).reset_index(drop=True)
fig, ax = plt.subplots(figsize=(11.5, 8.0))
y = range(len(df))
ax.barh(list(y), df.pct, color=BLUE, height=0.62, zorder=3)
ax.errorbar(
    df.pct,
    list(y),
    xerr=[df.pct - 100 * df.ci_low, 100 * df.ci_high - df.pct],
    fmt="none",
    ecolor="#333333",
    elinewidth=1,
    capsize=3,
    zorder=4,
)
for i, r in enumerate(df.itertuples()):
    ax.text(
        max(r.pct, 100 * r.ci_high) + 1.5,
        i,
        f"{r.pct:.1f}% (95% CI {100*r.ci_low:.1f}%-{100*r.ci_high:.1f}%)",
        va="center",
        ha="left",
        fontsize=9.8,
        color=TEXT_PRIMARY,
    )
ax.set_yticks(list(y))
ax.set_yticklabels(
    [
        f"{ATC_NAMES[r.atc_code]} (n={int(r.covered)}/{int(r.N)})"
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
    "% of core-list EMLc medicines in this group with at least one identified pediatric RCT",
    fontsize=12.5,
)
fig.tight_layout()
fig.savefig(OUT, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Wrote", OUT)
print(
    df[["atc_group", "covered", "N", "pct", "ci_low", "ci_high"]].to_string(index=False)
)
