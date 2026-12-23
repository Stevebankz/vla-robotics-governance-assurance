# Phase 3 — EU legal reassessment and reproducibility update

The Phase 3 analysis supersedes the EU cells of the archived Phase 2 four-stack matrix. The other 54 stack–submode pairs remain unchanged. The corpus cutoff is 18 December 2026. The authors confirm that the two human coders did not access previous scores or the original adjudicated matrix when performing the EU reassessment, and did not exchange new ratings until completion. The reported completion dates are 20 and 21 December 2026; coordinator approval was reported on 23 December 2026. The authors report a written original-coding confirmation dated 20 December 2026 and confirm that the written coder reports for both stages state that no AI-generated individual ratings or coding rationales were used. The dated original returned workbooks, individual confirmation reports and signatures are not part of this public package.

**Provenance limitation:** archived records include legacy template annotations and correspond to earlier prepared template records; their chronology cannot be reconstructed from the copies alone. Author confirmation of independent human generation and subsequent transcription is distinguished from computational reproduction of the recorded values. The source archive supplied on 23 December contains extracts and verification summaries whose SHA-256 hashes match its internal manifest. These do not match the original HTML file hashes recorded in the coder logs and cannot establish exact bytes consulted on the coding dates. The AI Act extract is incomplete. Neither historical records nor declarations have been overwritten. These analyses are not an independent legal audit or an authentication of human coding provenance.

## Reproduce

From the repository root:

```sh
python -m pip install numpy pandas matplotlib
python phase3/reproduce.py
python phase3/verify_agreement.py
python phase3/make_figures.py phase3
```

The third command reproduces the revised figures. The bounds use exact rational arithmetic. The agreement script resamples complete stack–submode rows preserving D3, D4 and both recorded ratings, with 5,000 samples per stage, seed 42, excluding undefined coefficients and rating pairs involving U from numeric calculations. The archived notebook used a dimension-level bootstrap instead; this revision reports separate stage and dimension estimates rather than pooled coefficients.

| Recorded result | Value |
|---|---|
| Matrix | 144 records; 134 numeric, 10 U |
| D3 pooled outer-minus-middle | [+0.167, +0.396] |
| D3 EU-only outer-minus-middle | [−0.111, +0.306] |
| D4 pooled outer-minus-middle | [−0.340, +0.201] |
| Reproducible tests among resolved D4 records | 0/65 |
| Strict combined pre-adjudication D3 | [−0.028, +0.743] |
| EU FM12b reduced from D3=2 to 1, pooled | [+0.153, +0.382] |
| EU FM12b reduced from D3=2 to 1, EU only | [−0.167, +0.250] |

The FM12b score of 2 is an adjudicated interpretation of vulnerability exploitation under AI Act Article 5(1)(b), not an explicit textual prohibition of emotional dependency. The downgrading scenario leaves the pooled direction positive and the EU-only result indeterminate. The sectoral delegated acts must apply no later than 2 August 2028.

## Files

- `phase3_scores_long.csv`: historical and revised dimension-level scores, clause locators and temporal status. The original column name `proposed_score` is retained for traceability and contains the recorded Phase 3 adjudicated values.
- `paired_ratings.csv`: reassessed EU and archived non-EU pairs for descriptive disagreement bounds; not a pooled human reliability estimate.
- `agreement_input_rows.csv`, `agreement_summary.csv`, `verify_agreement.py`: recorded agreement with stage-specific original post-calibration and EU reassessment inputs, numeric coefficients, row-bootstrap intervals and valid resample counts.
- `phase3_bounds.csv`, `phase3_layer_means.csv`, `reproduce.py`: regenerated bounds, layer means and sensitivity scenarios.
- `source_provenance.csv`: official legal version locators and archive-vs-workbook hash comparison.
- `make_figures.py`: figure generation.

Only author-authorized derived analytical records and code are released. Original private coder workbooks, declarations and signatures are not distributed. The proposed robotic safety tests are not physically validated.
