from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent / "outputs"
OUT.mkdir(exist_ok=True)

TRIAL_BANK = ROOT / "revise" / "Pediatric_RCT_trend.xlsx"
BURDEN = ROOT / "burden_of_disease_results" / "cause_age_heatmap_burden_share.csv"
NTRIALS = ROOT / "burden_of_disease_results" / "cause_age_heatmap_n_trials.csv"

BANDS = ["Neonate", "Infant", "Young child", "Child", "Adolescent"]
N_BOOT = 10_000
SEED = 20261121

burden = pd.read_csv(BURDEN, index_col=0)
ntrials_ref = pd.read_csv(NTRIALS, index_col=0)
causes = ntrials_ref.index.tolist()
burden = burden.reindex(causes)

df = pd.read_excel(TRIAL_BANK, sheet_name="all")
df = df[df["GBD_Level2_Cause"].isin(causes)].copy()
N = len(df)


W = np.zeros((N, len(BANDS)), dtype=float)
for i, value in enumerate(df["Age_Band"].fillna("").astype(str)):
    parts = [p.strip() for p in value.split("+") if p.strip() in BANDS]
    if parts:
        for part in parts:
            W[i, BANDS.index(part)] = 1 / len(parts)

cause = df["GBD_Level2_Cause"].to_numpy()
observed_counts = np.zeros((len(causes), len(BANDS)), dtype=float)
for ci, name in enumerate(causes):
    m = cause == name
    observed_counts[ci] = W[m].sum(axis=0)

total_weight = observed_counts.sum()
print(f"Trials: {N:,}; fractional age-weight total: {total_weight:,.1f}")


B = burden[BANDS].to_numpy(dtype=float) / 100.0
T = observed_counts / total_weight
ratio = np.divide(T, B, out=np.zeros_like(T), where=B > 0)
with np.errstate(divide="ignore", invalid="ignore"):
    log2_ratio = np.where(ratio > 0, np.log2(ratio), np.nan)

rng = np.random.default_rng(SEED)
boot_counts = np.zeros((N_BOOT, len(causes), len(BANDS)), dtype=float)
for b in range(N_BOOT):
    idx = rng.integers(0, N, N)
    for ci, name in enumerate(causes):
        take = idx[cause[idx] == name]
        if len(take):
            boot_counts[b, ci, :] = W[take].sum(axis=0)

boot_total = boot_counts.sum(axis=(1, 2))

boot_T = (boot_counts + 0.5) / (boot_total[:, None, None] + 2.5)
boot_ratio = np.divide(
    boot_T, B[None, :, :], out=np.full_like(boot_T, np.nan), where=B[None, :, :] > 0
)
boot_log2 = np.log2(boot_ratio)

rows = []
for ci, name in enumerate(causes):
    for bi, band in enumerate(BANDS):
        n = observed_counts[ci, bi]
        r = ratio[ci, bi]
        if n >= 5:
            lo, hi = np.percentile(boot_log2[:, ci, bi], [2.5, 97.5])
            method = "trial-level nonparametric bootstrap, 10,000 resamples, log2 scale"
        else:
            lo = hi = np.nan
            method = "not estimated for n<5"
        rows.append(
            {
                "cause_name": name,
                "age_band": band,
                "n_trials_fractional": n,
                "trial_share_pct": 100 * T[ci, bi],
                "burden_share_pct": 100 * B[ci, bi],
                "ratio": r,
                "ratio_ci_low": 2 ** lo if np.isfinite(lo) else np.nan,
                "ratio_ci_high": 2 ** hi if np.isfinite(hi) else np.nan,
                "log2_ratio": log2_ratio[ci, bi],
                "log2_ci_low": lo,
                "log2_ci_high": hi,
                "small_cell": n < 5,
                "ci_method": method,
            }
        )

out = pd.DataFrame(rows)
out.to_csv(OUT / "cause_age_ratios_with_ci.csv", index=False)
print(f"Wrote {OUT / 'cause_age_ratios_with_ci.csv'}")
print(out.head(12).to_string(index=False))
