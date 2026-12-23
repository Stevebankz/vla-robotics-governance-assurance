"""Replay recorded score agreement (NOT verified independent-human reliability).

The percentile bootstrap follows supplied notebook cell 6: 5000 paired
numeric dimension-level resamples, seed 42, including for pooled scores.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

merged = pd.read_csv(sys.argv[1], dtype=str)
OUTPUT_DIR = Path(sys.argv[2]); OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
assert len(merged)==72
def cohen_kappa(a, b, weights=None, labels=(0, 1, 2, 3)):
    k = len(labels)
    idx = {v: i for i, v in enumerate(labels)}
    O = np.zeros((k, k), dtype=float)
    for x, y in zip(a, b):
        O[idx[x], idx[y]] += 1.0
    n = O.sum()
    if n == 0:
        return np.nan
    O /= n
    E = np.outer(O.sum(axis=1), O.sum(axis=0))
    W = np.zeros((k, k), dtype=float)
    for i in range(k):
        for j in range(k):
            if weights is None:
                W[i, j] = 0.0 if i == j else 1.0
            elif weights == "linear":
                W[i, j] = abs(i - j) / (k - 1)
            elif weights == "quadratic":
                W[i, j] = ((i - j) ** 2) / ((k - 1) ** 2)
    denom = np.sum(W * E)
    return 1.0 - (np.sum(W * O) / denom) if denom > 0 else 1.0

def krippendorff_alpha_ordinal(a, b):
    vals = np.concatenate([a, b])
    cats = np.sort(np.unique(vals))
    if len(cats) <= 1:
        return 1.0
    idx_map = {c: i for i, c in enumerate(cats)}
    n = len(a)
    k = len(cats)
    O = np.zeros((k, k), dtype=float)
    for x, y in zip(a, b):
        i, j = idx_map[x], idx_map[y]
        O[i, j] += 1.0
        O[j, i] += 1.0
    n_c = O.sum(axis=1)
    N = 2.0 * n
    D = np.zeros((k, k), dtype=float)
    for i in range(k):
        for j in range(k):
            if i != j:
                lo, hi = min(i, j), max(i, j)
                s = sum(n_c[g] for g in range(lo, hi + 1)) - (n_c[lo] + n_c[hi]) / 2.0
                D[i, j] = s * s
    Do = np.sum(O * D) / N
    E = np.outer(n_c, n_c) - np.diag(n_c)
    De = np.sum(E * D) / (N * (N - 1.0))
    return 1.0 - Do / De if De > 0 else 1.0

def bootstrap_ci(a, b, metric_fn, n_boot=5000, seed=42):
    rng = np.random.default_rng(seed)
    n = len(a)
    boots = np.empty(n_boot, dtype=float)
    for i in range(n_boot):
        idx = rng.integers(0, n, size=n)
        boots[i] = metric_fn(a[idx], b[idx])
    return float(np.nanpercentile(boots, 2.5)), float(np.nanpercentile(boots, 97.5))

irr_rows = []
for scope_name, sub_df in [("All 72 pairs", merged), ("Post-calibration 62 pairs", merged[merged["Phase"] == "BLINDED"])]:
    for dim_lbl, col_a, col_b in [
        ("D3 (Specificity)", "D3_Score_A", "D3_Score_B"),
        ("D4 (Testability)", "D4_Score_A", "D4_Score_B"),
    ]:
        sa = sub_df[col_a].values
        sb = sub_df[col_b].values
        exact_pct = 100.0 * np.mean(sa == sb)
        num_mask = np.isin(sa, ["0", "1", "2", "3"]) & np.isin(sb, ["0", "1", "2", "3"])
        an = sa[num_mask].astype(int)
        bn = sb[num_mask].astype(int)
        k_unw = cohen_kappa(an, bn, weights=None)
        k_quad = cohen_kappa(an, bn, weights="quadratic")
        k_quad_lo, k_quad_hi = bootstrap_ci(an, bn, lambda x, y: cohen_kappa(x, y, weights="quadratic"))
        alpha_o = krippendorff_alpha_ordinal(an, bn)
        alpha_lo, alpha_hi = bootstrap_ci(an, bn, krippendorff_alpha_ordinal)
        irr_rows.append({
            "Scope": scope_name,
            "Dimension": dim_lbl,
            "N_Total": len(sa),
            "N_Numeric_Pairs": int(num_mask.sum()),
            "Exact_Agree_Pct": round(exact_pct, 1),
            "Cohen_Kappa_Unw": round(k_unw, 3),
            "Cohen_Kappa_Quad": round(k_quad, 3),
            "Kappa_Quad_95CI": f"[{k_quad_lo:.3f}, {k_quad_hi:.3f}]",
            "Kripp_Alpha_Ord": round(alpha_o, 3),
            "Alpha_Ord_95CI": f"[{alpha_lo:.3f}, {alpha_hi:.3f}]",
        })
    # Pooled D3 + D4
    sa_p = np.concatenate([sub_df["D3_Score_A"].values, sub_df["D4_Score_A"].values])
    sb_p = np.concatenate([sub_df["D3_Score_B"].values, sub_df["D4_Score_B"].values])
    exact_p = 100.0 * np.mean(sa_p == sb_p)
    nm_p = np.isin(sa_p, ["0", "1", "2", "3"]) & np.isin(sb_p, ["0", "1", "2", "3"])
    an_p, bn_p = sa_p[nm_p].astype(int), sb_p[nm_p].astype(int)
    kq_p = cohen_kappa(an_p, bn_p, weights="quadratic")
    kq_lo, kq_hi = bootstrap_ci(an_p, bn_p, lambda x, y: cohen_kappa(x, y, weights="quadratic"))
    al_p = krippendorff_alpha_ordinal(an_p, bn_p)
    al_lo, al_hi = bootstrap_ci(an_p, bn_p, krippendorff_alpha_ordinal)
    irr_rows.append({
        "Scope": scope_name,
        "Dimension": "Pooled (D3 + D4)",
        "N_Total": len(sa_p),
        "N_Numeric_Pairs": int(nm_p.sum()),
        "Exact_Agree_Pct": round(exact_p, 1),
        "Cohen_Kappa_Unw": round(cohen_kappa(an_p, bn_p, weights=None), 3),
        "Cohen_Kappa_Quad": round(kq_p, 3),
        "Kappa_Quad_95CI": f"[{kq_lo:.3f}, {kq_hi:.3f}]",
        "Kripp_Alpha_Ord": round(al_p, 3),
        "Alpha_Ord_95CI": f"[{al_lo:.3f}, {al_hi:.3f}]",
    })

irr_df = pd.DataFrame(irr_rows)
irr_df.to_csv(OUTPUT_DIR / "agreement_summary.csv", index=False)
print(irr_df.to_string(index=False))
