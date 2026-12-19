#!/usr/bin/env python3
"""Recalculate identification intervals from the frozen governance matrix.

Missing values remain unidentified. This script uses documented conditional
candidate lower bounds; it never treats an unreviewed cell as a verified zero.
No API keys, proprietary standards, or external service calls are required.
"""
from pathlib import Path
import argparse
import pandas as pd

SCENARIOS = ("verified_unconditional", "human_conditional", "combined_conditional", "combined_plus_S1")
THRESHOLDS = (1, 2, 3, "ordinal")
DIMENSIONS = ("D3", "D4")


def reproduce(matrix: pd.DataFrame) -> pd.DataFrame:
    assert len(matrix) == 180, "Expected 90 stack/submode pairs times two dimensions"
    assert set(matrix["dimension"]) == set(DIMENSIONS)
    assert set(matrix["group"]) == {"outer", "middle"}
    assert len(matrix[["stack", "submode", "dimension"]].drop_duplicates()) == 180
    for dim in DIMENSIONS:
        for group in ("outer", "middle"):
            weight = matrix.loc[(matrix.dimension == dim) & (matrix.group == group), "weight"].sum()
            assert abs(weight - 1.0) < 1e-8, (dim, group, weight)
    rows = []
    for scenario in SCENARIOS:
        for dimension in DIMENSIONS:
            section = matrix[matrix.dimension == dimension]
            if scenario == "verified_unconditional":
                candidate = section.final_score
            elif scenario == "human_conditional":
                candidate = section.human_conditional_score
            elif scenario == "combined_conditional":
                candidate = section.combined_conditional_score
            else:
                candidate = pd.concat([section.combined_conditional_score, section.future_candidate_score], axis=1).max(axis=1)

            for threshold in THRESHOLDS:
                cap = 3 if threshold == "ordinal" else 1
                lower = candidate.fillna(0) if threshold == "ordinal" else candidate.ge(threshold).astype(int)
                for omit in ("none", *sorted(matrix["stack"].unique())):
                    selected = section if omit == "none" else section[section["stack"] != omit]
                    means = {}
                    for group in ("outer", "middle"):
                        subset = selected[selected.group == group]
                        means[group] = (lower.loc[subset.index] * subset.weight).sum() / subset.weight.sum()
                    rows.append((scenario, dimension, threshold, omit, means["outer"] - cap, cap - means["middle"]))
    return pd.DataFrame(rows, columns=("scenario", "dimension", "threshold", "omitted_stack", "contrast_lower", "contrast_upper"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--matrix", default="data/governance_matrix.csv")
    parser.add_argument("--output", default="results/reproduced_bounds.csv")
    parser.add_argument("--check", action="store_true", help="Compare with committed frozen results")
    args = parser.parse_args()
    computed = reproduce(pd.read_csv(args.matrix))
    assert len(computed) == 192
    assert (computed.contrast_lower <= 0).all() and (computed.contrast_upper >= 0).all()
    if args.check:
        frozen = pd.read_csv("results/identification_bounds.csv")
        computed_check = computed.copy()\n        frozen_check = frozen.copy()\n        computed_check["threshold"] = computed_check["threshold"].astype(str)\n        frozen_check["threshold"] = frozen_check["threshold"].astype(str)\n        pd.testing.assert_frame_equal(computed_check, frozen_check, check_dtype=False, check_exact=False, atol=1e-11)
        print("PASS: 192 configurations match the frozen results")
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    computed.to_csv(out, index=False)
    print(f"Wrote {len(computed)} configurations to {out}")


if __name__ == "__main__":
    main()
