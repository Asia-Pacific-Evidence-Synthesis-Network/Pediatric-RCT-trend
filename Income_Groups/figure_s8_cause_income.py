from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00_Shared"))
from common import DIVERGING, SURFACE, TEXT_PRIMARY, TEXT_SECONDARY

DATA = ROOT / "revise" / "figures_ci" / "outputs" / "s8_income_cause_ratios_with_ci.csv"
OUT = ROOT / "revise" / "figures_with_CI" / "Figure_S8.png"

df = pd.read_csv(DATA)
groups = ["LIC", "LMIC", "UMIC", "HIC"]
cause_order = df[df["income_group"] == "LIC"]["cause"].tolist()

mat = np.full((len(groups), len(cause_order)), np.nan)
for i, group in enumerate(groups):
    sub = df[df["income_group"] == group].set_index("cause").reindex(cause_order)
    mat[i, :] = sub["log2_ratio"].to_numpy(dtype=float)

fig, ax = plt.subplots(figsize=(17.5, 7.2))
cmap = DIVERGING.copy()
cmap.set_bad("#f2f2f2")
vmax = 5
norm = TwoSlopeNorm(vmin=-vmax, vcenter=0, vmax=vmax)
im = ax.imshow(np.ma.masked_invalid(mat), cmap=cmap, norm=norm, aspect="auto")

ax.set_xticks(range(len(cause_order)))
ax.set_xticklabels(cause_order, fontsize=8.9)
plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")
ax.set_yticks(range(len(groups)))
ax.set_yticklabels(groups, fontsize=12.5)
ax.tick_params(axis="both", which="major", length=0)

for spine in ax.spines.values():
    spine.set_visible(False)
ax.set_xticks(np.arange(-0.5, len(cause_order), 1), minor=True)
ax.set_yticks(np.arange(-0.5, len(groups), 1), minor=True)
ax.grid(which="minor", color=SURFACE, linewidth=1.5)
ax.tick_params(which="minor", length=0)

for i, group in enumerate(groups):
    sub = df[df["income_group"] == group].set_index("cause").reindex(cause_order)
    for j, cause in enumerate(cause_order):
        r = sub.loc[cause]
        n = int(r["n_trials"])
        if n == 0 or not np.isfinite(r["log2_ratio"]):
            ax.text(
                j,
                i,
                "no\ntrials",
                ha="center",
                va="center",
                fontsize=7.5,
                color="#777777",
                linespacing=1.05,
            )
            continue
        ratio = float(r["ratio"])
        if n < 5:
            label = f"{ratio:.2f}\n(n<5)"
        else:
            label = f"{ratio:.2f}\n({r['ratio_ci_low']:.2f}-{r['ratio_ci_high']:.2f})"
        color = "white" if abs(float(r["log2_ratio"])) > vmax * 0.6 else TEXT_PRIMARY
        ax.text(
            j,
            i,
            label,
            ha="center",
            va="center",
            fontsize=7.8,
            color=color,
            linespacing=1.18,
        )

cbar = fig.colorbar(
    im, ax=ax, orientation="vertical", fraction=0.018, pad=0.01, extend="both"
)
ticks = [-4, -2, 0, 2, 4]
cbar.set_ticks(ticks)
cbar.set_ticklabels([f"{2**t:.2f}" for t in ticks])
cbar.set_label(
    "RCT-to-burden ratio (log2 scale; 1.0 = proportional to burden)", fontsize=10.2
)
cbar.ax.tick_params(labelsize=9.0)

fig.tight_layout(rect=[0, 0.04, 1, 1])
fig.savefig(OUT, dpi=300, bbox_inches="tight")
plt.close(fig)
print(f"Wrote {OUT}")
