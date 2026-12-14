from __future__ import annotations
import sys, re
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00_Shared"))
from common import BLUE, ORANGE, GRID, TEXT_PRIMARY, TEXT_SECONDARY, clear_axes

SRC = (
    ROOT
    / "revise"
    / "Supplementary_Tables"
    / "Supplementary_Table_S5_2000_onward_sensitivity.xlsx"
)
OUT = ROOT / "revise" / "figures_with_CI" / "Figure_S11.png"
df = pd.read_excel(SRC, sheet_name="Table S5", skiprows=3).dropna(
    subset=["Cause", "2000+ trials, n"]
)
df = df[df.Cause != "Total"].copy()
df["n"] = df["2000+ trials, n"].astype(str).str.replace(",", "").astype(int)
df[["ratio", "ci_low", "ci_high"]] = (
    df["2000+ ratio (95% CI)"]
    .str.extract(r"^([0-9.]+) \(([0-9.]+)-([0-9.]+)\)")
    .astype(float)
)
df["log2_ratio"] = np.log2(df.ratio)
df["log2_lo"] = np.log2(df.ci_low)
df["log2_hi"] = np.log2(df.ci_high)
df["trial_share"] = 100 * df.n / df.n.sum()
df["burden_share"] = df.trial_share / df.ratio
df = df.sort_values("log2_ratio", ascending=True).reset_index(drop=True)
fig, ax = plt.subplots(figsize=(14.0, 14.2))
y = np.arange(len(df))
colors = [BLUE if v > 0 else ORANGE for v in df.log2_ratio]
ax.barh(y, df.log2_ratio, color=colors, height=0.64, zorder=3)
ax.errorbar(
    df.log2_ratio,
    y,
    xerr=[df.log2_ratio - df.log2_lo, df.log2_hi - df.log2_ratio],
    fmt="none",
    ecolor="#333333",
    elinewidth=1,
    capsize=2.8,
    zorder=4,
)
for i, r in enumerate(df.itertuples()):
    if r.log2_ratio >= 0:
        xpos = r.log2_hi + 0.08
        ha = "left"
    else:
        xpos = r.log2_lo - 0.08
        ha = "right"
    ax.text(
        xpos,
        i + 0.17,
        f"{r.ratio:.2f} (95% CI {r.ci_low:.2f}-{r.ci_high:.2f})",
        va="center",
        ha=ha,
        fontsize=15.5,
        color=TEXT_PRIMARY,
    )
    ax.text(
        xpos,
        i - 0.17,
        f"{r.trial_share:.1f}% vs {r.burden_share:.1f}%",
        va="center",
        ha=ha,
        fontsize=11.5,
        color=TEXT_PRIMARY,
    )
ax.axvline(0, color=TEXT_SECONDARY, linewidth=1)
ax.set_yticks(y)
ax.set_yticklabels(
    [f"{r.Cause} (n={int(r.n):,})" for r in df.itertuples()], fontsize=14.5
)
ax.set_ylabel("GBD Level-2 cause", fontsize=15)
clear_axes(ax)
ax.spines["bottom"].set_visible(True)
ax.grid(axis="x", color=GRID, linewidth=0.7, zorder=0)
ax.set_axisbelow(True)
ax.set_xlim(-9, 6.5)
ticks = [-4, -2, 0, 2, 4]
ax.set_xticks(ticks)
ax.set_xticklabels([f"{2**t:.2f}" for t in ticks], fontsize=14)
ax.set_xlabel("RCT-to-burden ratio (log2 scale)", fontsize=15)
fig.tight_layout()
fig.savefig(OUT, dpi=300, bbox_inches="tight")
plt.close(fig)
print("Wrote", OUT)
print(
    df[
        ["Cause", "n", "ratio", "ci_low", "ci_high", "trial_share", "burden_share"]
    ].to_string(index=False)
)
