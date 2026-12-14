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

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00_Shared"))
from shared.stats_utils import proportion_ci

DATA = ROOT / "burden_of_disease_results" / "income_group_overall_alignment.csv"
OUT = ROOT / "revise" / "figures_with_CI" / "Figure_S7.png"
OUT_CSV = (
    ROOT
    / "revise"
    / "figures_ci"
    / "outputs"
    / "s7_income_overall_alignment_with_ci.csv"
)

df = pd.read_csv(DATA)
df = df.rename(columns={"Unnamed: 0": "income_group"})
order = ["LIC", "LMIC", "UMIC", "HIC"]
df["income_group"] = pd.Categorical(df["income_group"], categories=order, ordered=True)
df = df.sort_values("income_group").reset_index(drop=True)

n_total = 8279
rows = []
for r in df.itertuples():
    p = r.trial_share_pct
    lo = r.ci_low_pct
    hi = r.ci_high_pct
    rows.append(
        {
            "income_group": r.income_group,
            "n_trials": r.n_trials,
            "trial_share_pct": p,
            "ci_low_pct": lo,
            "ci_high_pct": hi,
            "burden_share_pct": r.burden_share_pct,
        }
    )
out = pd.DataFrame(rows)
out.to_csv(OUT_CSV, index=False)

fig, ax = plt.subplots(figsize=(8.5, 5.8))
x = np.arange(len(out))
w = 0.36
ax.bar(
    x - w / 2,
    out["trial_share_pct"],
    width=w,
    color=BLUE,
    label="Share of pediatric RCTs (95% CI)",
    zorder=3,
)
ax.bar(
    x + w / 2,
    out["burden_share_pct"],
    width=w,
    color=ORANGE,
    label="Share of pediatric DALYs",
    zorder=3,
)
ax.errorbar(
    x - w / 2,
    out["trial_share_pct"],
    yerr=[
        out["trial_share_pct"] - out["ci_low_pct"],
        out["ci_high_pct"] - out["trial_share_pct"],
    ],
    fmt="none",
    ecolor="#333333",
    elinewidth=1.0,
    capsize=3,
    zorder=4,
)
for i, r in out.iterrows():
    ax.text(
        i - w / 2,
        r["ci_high_pct"] + 0.8,
        f"{r['trial_share_pct']:.1f}%",
        ha="center",
        fontsize=10.0,
    )
    ax.text(
        i + w / 2,
        r["burden_share_pct"] + 0.8,
        f"{r['burden_share_pct']:.1f}%",
        ha="center",
        fontsize=10.0,
    )

ax.set_xticks(x)
ax.set_xticklabels(out["income_group"], fontsize=12.5)
ax.set_ylabel("Share (%)", fontsize=12.5)
ax.set_ylim(0, 65)
ax.yaxis.grid(True, color=GRID, linewidth=0.7, zorder=0)
ax.set_axisbelow(True)
clear_axes(ax)
ax.spines["left"].set_visible(True)
ax.legend(
    loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=2, frameon=False, fontsize=10.6
)
fig.tight_layout(rect=[0, 0.04, 1, 0.94])
fig.savefig(OUT, dpi=300, bbox_inches="tight")
plt.close(fig)
print(f"Wrote {OUT}")
print(f"Wrote {OUT_CSV}")
print(out.to_string(index=False))
