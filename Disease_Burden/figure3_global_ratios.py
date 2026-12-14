from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00_Shared"))
from common import BLUE, GRID, NAVY, ORANGE, TEXT_PRIMARY, TEXT_SECONDARY, clear_axes

DATA = (
    ROOT
    / "revise"
    / "confidence_intervals"
    / "outputs"
    / "tables"
    / "rct_to_burden_ratios_with_ci.csv"
)
OUT = ROOT / "revise" / "figures_with_CI" / "Figure_3.png"

df = pd.read_csv(DATA).sort_values("log2_ratio", ascending=True).reset_index(drop=True)

fig, ax = plt.subplots(figsize=(14.0, 14.2))
y = np.arange(len(df))
colors = [BLUE if v > 0 else ORANGE for v in df["log2_ratio"]]
ax.barh(y, df["log2_ratio"], color=colors, height=0.64, zorder=3)

lower = df["log2_ratio"] - df["log2_ci_low"]
upper = df["log2_ci_high"] - df["log2_ratio"]
ax.errorbar(
    df["log2_ratio"],
    y,
    xerr=[lower, upper],
    fmt="none",
    ecolor="#333333",
    elinewidth=1.0,
    capsize=2.8,
    zorder=4,
)

for i, r in enumerate(df.itertuples()):
    if r.log2_ratio >= 0:
        xpos = r.log2_ci_high + 0.08
        ha = "left"
    else:
        xpos = r.log2_ci_low - 0.08
        ha = "right"
    ax.text(
        xpos,
        i + 0.17,
        f"{r.ratio:.2f} (95% CI {r.ratio_ci_low:.2f}-{r.ratio_ci_high:.2f})",
        va="center",
        ha=ha,
        fontsize=15.5,
        color=TEXT_PRIMARY,
    )
    ax.text(
        xpos,
        i - 0.17,
        f"{r.trial_share_pct:.1f}% vs {r.burden_share_pct:.1f}%",
        va="center",
        ha=ha,
        fontsize=11.5,
        color=TEXT_PRIMARY,
    )

ax.axvline(0, color=TEXT_SECONDARY, linewidth=1)
ax.set_yticks(y)
ax.set_yticklabels(
    [f"{r.cause_name} (n={int(r.n_trials):,})" for r in df.itertuples()], fontsize=14.5
)
ax.set_ylabel("GBD Level-2 cause", fontsize=15.0)
clear_axes(ax)
ax.spines["bottom"].set_visible(True)
ax.grid(axis="x", color=GRID, linewidth=0.7, zorder=0)
ax.set_axisbelow(True)

xmin, xmax = -9.0, 6.5
ax.set_xlim(xmin, xmax)
ticks = [-4, -2, 0, 2, 4]
ax.set_xticks(ticks)
ax.set_xticklabels([f"{2**t:.2f}" for t in ticks], fontsize=14.0)
ax.set_xlabel("RCT-to-burden ratio (log2 scale)", fontsize=15.0)
fig.tight_layout(rect=[0, 0.035, 1, 1])
fig.savefig(OUT, dpi=300, bbox_inches="tight")
plt.close(fig)
print(f"Wrote {OUT}")
