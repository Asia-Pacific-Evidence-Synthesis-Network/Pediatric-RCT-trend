from __future__ import annotations
import sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00_Shared"))
from common import ATC_NAMES, BLUE, GRID, TEXT_PRIMARY, TEXT_SECONDARY, clear_axes

DATA = HERE / "atc_group_shares_ATCv2.csv"
OUT = HERE / "Figure_S5.png"
df = (
    pd.read_csv(DATA)
    .sort_values("pct_of_all_trials", ascending=True)
    .reset_index(drop=True)
)
fig, ax = plt.subplots(figsize=(11.8, 8.7))
y = range(len(df))
ax.barh(list(y), df.pct_of_all_trials, color=BLUE, height=0.64, zorder=3)
ax.errorbar(
    df.pct_of_all_trials,
    list(y),
    xerr=[df.pct_of_all_trials - df.ci_low_pct, df.ci_high_pct - df.pct_of_all_trials],
    fmt="none",
    ecolor="#333333",
    elinewidth=1,
    capsize=2.6,
    zorder=4,
)
for i, r in enumerate(df.itertuples()):
    ax.text(
        max(r.pct_of_all_trials, r.ci_high_pct) + 0.7,
        i,
        f"{r.pct_of_all_trials:.1f}% (95% CI {r.ci_low_pct:.1f}%-{r.ci_high_pct:.1f}%)",
        va="center",
        ha="left",
        fontsize=9.5,
        color=TEXT_PRIMARY,
        linespacing=1.0,
    )
ax.set_yticks(list(y))
ax.set_yticklabels(
    [
        f'{ATC_NAMES[r.atc_code] if r.atc_code!="Other" else "Other (no ATC group)"} (n={r.n_trials_with_group:,})'
        for r in df.itertuples()
    ],
    fontsize=11.2,
)
ax.set_xlim(0, 50)
ax.set_xticks(range(0, 41, 10))
ax.set_xticklabels([f"{t}%" for t in range(0, 41, 10)])
ax.xaxis.grid(True, color=GRID, linewidth=0.7, zorder=0)
ax.set_axisbelow(True)
clear_axes(ax)
ax.set_xlabel("% of 12,603 trials with identifiable ATC classifications", fontsize=12.5)
fig.savefig(OUT, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Wrote", OUT)
