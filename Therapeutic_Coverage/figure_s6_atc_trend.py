from __future__ import annotations
import sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00_Shared"))
from common import GRID, TEXT_PRIMARY, TEXT_SECONDARY

CAT8 = [
    "#2a78d6",
    "#eb6834",
    "#1baf7a",
    "#eda100",
    "#e87ba4",
    "#008300",
    "#4a3aa7",
    "#e34948",
]
NAMES = {
    "N": "Nervous system",
    "J": "Antiinfectives for systemic use",
    "R": "Respiratory system",
    "A": "Alimentary tract & metabolism",
    "H": "Systemic hormonal preparations",
    "C": "Cardiovascular system",
    "L": "Antineoplastic & immunomodulating agents",
    "P": "Antiparasitic products, insecticides & repellents",
}
codes = ["N", "J", "R", "A", "H", "C", "L", "P"]
df = pd.read_excel(ROOT / "revise" / "Pediatric_RCT_trend.xlsx", sheet_name="all")
df = df[df.Decade.notna() & (df.Decade != "Before 1960")]
rows = []
for d, label in [
    ("1960-1969", "1960-1969"),
    ("1970-1979", "1970-1979"),
    ("1980-1989", "1980-1989"),
    ("1990-1999", "1990-1999"),
    ("2000-2009", "2000-2009"),
    ("2010-2019", "2010-2019"),
    ("2020-2029", "2020-2023"),
]:
    sub = df[(df.Decade == d) & df.ATC_Level1.notna()]
    n = len(sub)
    out = {"Decade": label, "n_trials": n}
    for c in codes:
        k = (
            sub.ATC_Level1.fillna("")
            .astype(str)
            .str.split("+")
            .apply(lambda xs: c in [x.strip() for x in xs])
            .sum()
        )
        out[c] = 100 * k / n
    rows.append(out)
out = pd.DataFrame(rows)
out.to_csv(HERE / "atc_trend_by_decade_ATCv2.csv", index=False)
fig, ax = plt.subplots(figsize=(13.5, 6.5))
for i, c in enumerate(codes):
    ax.plot(
        out.Decade,
        out[c],
        color=CAT8[i],
        linewidth=2,
        marker="o",
        markersize=5,
        label=f"{c} — {NAMES[c]}",
        zorder=3,
    )
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.set_axisbelow(True)
ax.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)
ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=100, decimals=0))
ax.set_ylabel("Share of classified trials (%)", fontsize=12.5)
ax.set_xlabel("Decade", fontsize=12.5)
ax.set_xticklabels(
    [d if d != "2020-2023" else "2020-2023\n(partial)" for d in out.Decade]
)
plt.xticks(rotation=30, ha="right")
ax.legend(
    loc="upper left",
    bbox_to_anchor=(1.02, 1),
    frameon=False,
    fontsize=11.2,
    title="ATC group",
    title_fontsize=11.2,
)
fig.savefig(HERE / "Figure_S6.png", dpi=300, bbox_inches="tight")
plt.close(fig)
print("Wrote", HERE / "Figure_S6.png")
