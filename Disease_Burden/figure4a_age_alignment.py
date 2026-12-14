from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00_Shared"))
from common import (
    BANDS,
    BLUE,
    GRID,
    NAVY,
    ORANGE,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    clear_axes,
)

AGE_CI = (
    ROOT
    / "revise"
    / "confidence_intervals"
    / "outputs"
    / "tables"
    / "age_band_shares_with_ci.csv"
)
ALIGN = ROOT / "burden_of_disease_results" / "perspective3_age_band_alignment.csv"
OUT = ROOT / "revise" / "figures_with_CI" / "Figure_4A.png"

ci = pd.read_csv(AGE_CI).set_index("age_band").reindex(BANDS)
burden = pd.read_csv(ALIGN, index_col=0).reindex(BANDS)

fig, ax = plt.subplots(figsize=(8.5, 6.0))
x = np.arange(len(BANDS))
w = 0.35
trial = ci["share_pct"].to_numpy()
burden_vals = burden["burden_share_pct"].to_numpy()

ax.bar(
    x - w / 2, trial, width=w, color=BLUE, label="Fractional age-band share", zorder=3
)
ax.bar(
    x + w / 2,
    burden_vals,
    width=w,
    color=ORANGE,
    label="Share of pediatric DALYs\n(average annual 1990-2022)",
    zorder=3,
)
for i, band in enumerate(BANDS):
    ax.text(
        i - w / 2,
        trial[i] + 0.7,
        f"{trial[i]:.1f}%",
        ha="center",
        fontsize=10.6,
        color=TEXT_PRIMARY,
    )
    ax.text(
        i + w / 2,
        burden_vals[i] + 0.7,
        f"{burden_vals[i]:.1f}%",
        ha="center",
        fontsize=10.6,
        color=TEXT_PRIMARY,
    )

ax.set_xticks(x)
ax.set_xticklabels(BANDS, fontsize=12.5)
ax.set_ylabel("Share (%)", fontsize=12.5)
ax.set_ylim(0, max(trial.max(), burden_vals.max()) * 1.26)
ax.yaxis.grid(True, color=GRID, linewidth=0.7, zorder=0)
ax.set_axisbelow(True)
clear_axes(ax)
ax.spines["left"].set_visible(True)
ax.legend(loc="upper right", frameon=False, fontsize=10.5)
fig.tight_layout()
fig.savefig(OUT, dpi=300, bbox_inches="tight")
plt.close(fig)
print(f"Wrote {OUT}")
