from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "revise" / "figures_ci" / "outputs" / "s8_income_cause_ratios_with_ci.csv"
m = pd.read_csv(ROOT / "revise" / "income_membership.csv")
burden = pd.read_csv(
    ROOT
    / "burden_of_disease_results"
    / "perspective4_income_group_alignment_by_cause.csv"
)
heat = pd.read_csv(
    ROOT / "burden_of_disease_results" / "income_group_cause_heatmap_log2_ratio.csv"
)
cause_order = heat.columns.drop("income_group").tolist()
short = {
    "Low-income": "LIC",
    "Lower-middle-income": "LMIC",
    "Upper-middle-income": "UMIC",
    "High-income": "HIC",
}
B = 10000
rng = np.random.default_rng(20261207)
rows = []
for g, sh in short.items():
    sub = m[(m.income_group == g) & m.GBD_Level2_Cause.notna()]
    n_group = len(sub)
    counts = (
        sub.GBD_Level2_Cause.value_counts()
        .reindex(cause_order)
        .fillna(0)
        .astype(int)
        .values
    )
    b = burden[burden.income_group == sh].set_index("cause").reindex(cause_order)
    burden_share = b.burden_share_pct.values / 100
    trial_share = counts / n_group
    ratio = np.divide(
        trial_share,
        burden_share,
        out=np.zeros_like(trial_share, dtype=float),
        where=burden_share > 0,
    )
    with np.errstate(divide="ignore", invalid="ignore"):
        log2 = np.where(ratio > 0, np.log2(ratio), np.nan)
    p = counts / n_group
    if p is None:
        continue
    boot = rng.multinomial(n_group, p, size=B)
    bs = (boot + 0.5) / (n_group + 2.5)
    br = bs / burden_share[None, :]
    bl = np.log2(br)
    for i, c in enumerate(cause_order):
        k = int(counts[i])
        if k >= 5:
            lo, hi = np.percentile(bl[:, i], [2.5, 97.5])
            method = "multinomial bootstrap within income group, 10,000 resamples, log2 scale"
        else:
            lo = hi = np.nan
            method = "not estimated for n<5"
        rows.append(
            {
                "income_group": sh,
                "cause": c,
                "n_trials": k,
                "group_n": n_group,
                "trial_share_pct": 100 * trial_share[i],
                "burden_share_pct": 100 * burden_share[i],
                "ratio": ratio[i],
                "ratio_ci_low": 2 ** lo if np.isfinite(lo) else np.nan,
                "ratio_ci_high": 2 ** hi if np.isfinite(hi) else np.nan,
                "log2_ratio": log2[i],
                "log2_ci_low": lo,
                "log2_ci_high": hi,
                "small_cell": k < 5,
                "ci_method": method,
            }
        )
pd.DataFrame(rows).to_csv(OUT, index=False)
print("Wrote", OUT, len(rows))
