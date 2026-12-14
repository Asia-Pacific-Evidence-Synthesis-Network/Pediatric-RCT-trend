from __future__ import annotations
import sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00_Shared"))
from common import SEQ_BLUE, SURFACE, TEXT_PRIMARY

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00_Shared"))
from shared.stats_utils import proportion_ci

MEM = ROOT / "revise" / "income_membership.csv"
OUT = ROOT / "revise" / "figures_with_CI" / "Figure_S3.png"
OUT_CSV = HERE / "outputs" / "s3_topic_by_income_with_ci.csv"
m = pd.read_csv(MEM)
m = m[m.Topic_Category.notna() & (m.Topic_Category != "Other/unclassified")]
topics = m.Topic_Category.drop_duplicates().tolist()
groups = [
    ("LIC", "Low-income"),
    ("LMIC", "Lower-middle-income"),
    ("UMIC", "Upper-middle-income"),
    ("HIC", "High-income"),
]
mat = np.zeros((4, len(topics)))
lo = np.zeros_like(mat)
hi = np.zeros_like(mat)
rows = []
for gi, (short, g) in enumerate(groups):
    s = m[m.income_group == g]
    n = len(s)
    for ti, t in enumerate(topics):
        k = int((s.Topic_Category == t).sum())
        p = 100 * k / n
        a, b, _ = proportion_ci(k, n)
        mat[gi, ti] = p
        lo[gi, ti] = 100 * a
        hi[gi, ti] = 100 * b
        rows.append(
            {
                "topic": t,
                "income_group": short,
                "n": k,
                "denominator": n,
                "pct": p,
                "ci_low_pct": 100 * a,
                "ci_high_pct": 100 * b,
            }
        )
pd.DataFrame(rows).to_csv(OUT_CSV, index=False)
fig, ax = plt.subplots(figsize=(14.2, 5.7))
im = ax.imshow(mat, cmap=SEQ_BLUE, vmin=0, vmax=80, aspect="auto")
ax.set_yticks(range(4))
ax.set_yticklabels(
    [f"{s} (n={int(m[m.income_group==g].shape[0]):,})" for s, g in groups],
    fontsize=12.5,
)
ax.set_xticks(range(len(topics)))
ax.set_xticklabels(topics, fontsize=9.5)
plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")
ax.tick_params(axis="both", which="major", length=0)
for sp in ax.spines.values():
    sp.set_visible(False)
ax.set_xticks(np.arange(-0.5, len(topics), 1), minor=True)
ax.set_yticks(np.arange(-0.5, 4, 1), minor=True)
ax.grid(which="minor", color=SURFACE, linewidth=2.2)
ax.tick_params(which="minor", length=0)
for i in range(4):
    for j in range(len(topics)):
        v = mat[i, j]
        color = "white" if v > 48 else TEXT_PRIMARY
        ax.text(
            j,
            i,
            f"{v:.1f}%\n({lo[i,j]:.1f}%-{hi[i,j]:.1f}%)",
            ha="center",
            va="center",
            fontsize=8.2,
            color=color,
            linespacing=0.95,
        )
cbar = fig.colorbar(im, ax=ax, orientation="vertical", fraction=0.022, pad=0.012)
cbar.set_label("% of classified trials", fontsize=10.6)
cbar.ax.tick_params(labelsize=9.4)
fig.tight_layout()
fig.savefig(OUT, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Wrote", OUT)
