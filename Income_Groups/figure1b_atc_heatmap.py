from __future__ import annotations
import sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00_Shared"))
from common import ATC_NAMES, SEQ_BLUE, SURFACE, TEXT_PRIMARY, TEXT_SECONDARY

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00_Shared"))
from shared.stats_utils import proportion_ci

DATA = HERE / "income_group_atc_distribution_ATCv2.csv"
OUT = HERE / "Figure_1B.png"
df = pd.read_csv(DATA).set_index("income_group").reindex(["LIC", "LMIC", "UMIC", "HIC"])
letters = list("ABCDGHJLMNPRSV")
mat = df[letters].to_numpy(float)
ci_low = np.zeros_like(mat)
ci_high = np.zeros_like(mat)
for i, g in enumerate(df.index):
    n = int(df.loc[g, "n_trials"])
    for j, p in enumerate(mat[i]):
        k = int(round(p * n / 100))
        lo, hi, _ = proportion_ci(k, n)
        ci_low[i, j] = 100 * lo
        ci_high[i, j] = 100 * hi
fig, ax = plt.subplots(figsize=(14.2, 5.3))
im = ax.imshow(mat, cmap=SEQ_BLUE, vmin=0, vmax=float(mat.max()), aspect="auto")
ax.set_yticks(range(4))
ax.set_yticklabels(
    [f'{g} (n={int(df.loc[g,"n_trials"]):,})' for g in df.index], fontsize=12.5
)
labels = [ATC_NAMES[l] for l in letters]
ax.set_xticks(range(len(letters)))
ax.set_xticklabels(labels, fontsize=9.5)
plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")
ax.tick_params(axis="both", which="major", length=0)
for s in ax.spines.values():
    s.set_visible(False)
ax.set_xticks(np.arange(-0.5, len(letters), 1), minor=True)
ax.set_yticks(np.arange(-0.5, 4, 1), minor=True)
ax.grid(which="minor", color=SURFACE, linewidth=2.2)
ax.tick_params(which="minor", length=0)
for i in range(4):
    for j in range(len(letters)):
        v = mat[i, j]
        color = "white" if v > float(mat.max()) * 0.55 else TEXT_PRIMARY
        ax.text(
            j,
            i,
            f"{v:.1f}%\n({ci_low[i,j]:.1f}%-{ci_high[i,j]:.1f}%)",
            ha="center",
            va="center",
            fontsize=7.9,
            color=color,
            linespacing=0.95,
        )
cbar = fig.colorbar(im, ax=ax, orientation="vertical", fraction=0.022, pad=0.012)
cbar.set_label("% of each income group's trials", fontsize=10.6)
cbar.ax.tick_params(labelsize=9.4)
fig.savefig(OUT, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Wrote", OUT)
