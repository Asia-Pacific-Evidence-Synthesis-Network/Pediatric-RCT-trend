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
    GRID,
    INCOME_COLORS,
    NAVY,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    clear_axes,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00_Shared"))
from shared.stats_utils import proportion_ci

MEMBERSHIP = ROOT / "revise" / "income_membership.csv"
OUT = ROOT / "revise" / "figures_with_CI" / "Figure_S4.png"
OUT_CSV = (
    ROOT / "revise" / "figures_ci" / "outputs" / "s4_age_band_by_income_with_ci.csv"
)

m = pd.read_csv(MEMBERSHIP)

labels = {
    "Low-income": "LIC",
    "Lower-middle-income": "LMIC",
    "Upper-middle-income": "UMIC",
    "High-income": "HIC",
}
order = ["Low-income", "Lower-middle-income", "Upper-middle-income", "High-income"]

rows = []
for g in order:
    sub = m[m["income_group"] == g]
    n = len(sub)
    for band in BANDS:
        k = int(
            sub["Age_Band"]
            .fillna("")
            .astype(str)
            .apply(lambda s: band in [x.strip() for x in s.split("+")])
            .sum()
        )
        lo, hi, _ = proportion_ci(k, n)
        rows.append(
            {
                "income_group": labels[g],
                "age_band": band,
                "n_with_band": k,
                "denominator": n,
                "pct": 100 * k / n,
                "ci_low_pct": 100 * lo,
                "ci_high_pct": 100 * hi,
            }
        )
out = pd.DataFrame(rows)
out.to_csv(OUT_CSV, index=False)

fig, ax = plt.subplots(figsize=(10.5, 6.4))
x = np.arange(len(BANDS))
w = 0.19
for gi, g in enumerate(order):
    sub = out[out["income_group"] == labels[g]].set_index("age_band").reindex(BANDS)
    vals = sub["pct"].to_numpy()
    lo = sub["ci_low_pct"].to_numpy()
    hi = sub["ci_high_pct"].to_numpy()
    pos = x + (gi - 1.5) * w
    ax.bar(
        pos,
        vals,
        width=w,
        color=INCOME_COLORS[labels[g]],
        label=f"{labels[g]} (n={sub['denominator'].iloc[0]:,})",
        zorder=3,
    )
    ax.errorbar(
        pos,
        vals,
        yerr=[vals - lo, hi - vals],
        fmt="none",
        ecolor="#333333",
        elinewidth=0.9,
        capsize=2.2,
        zorder=4,
    )
    for xp, v, h in zip(pos, vals, hi):
        ax.text(
            xp,
            h + 0.8,
            f"{v:.1f}",
            ha="center",
            va="bottom",
            fontsize=8.4,
            color=TEXT_PRIMARY,
        )

ax.set_xticks(x)
ax.set_xticklabels(BANDS, fontsize=11.9)
ax.set_ylabel("% of trials in each income group", fontsize=12.5)
ax.set_ylim(0, 100)
ax.yaxis.grid(True, color=GRID, linewidth=0.7, zorder=0)
ax.set_axisbelow(True)
clear_axes(ax)
ax.spines["left"].set_visible(True)
ax.legend(
    title="Country income group",
    loc="upper right",
    frameon=False,
    fontsize=9.8,
    title_fontsize=10.6,
    ncol=2,
)
fig.tight_layout(rect=[0, 0.035, 1, 1])
fig.savefig(OUT, dpi=300, bbox_inches="tight")
plt.close(fig)
print(f"Wrote {OUT}")
print(f"Wrote {OUT_CSV}")
print(out.to_string(index=False))
