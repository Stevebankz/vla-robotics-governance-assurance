# From Language to Motion: Governance Gaps in Vision–Language–Action Robot Safety

## Latest release — Phase 3 strengthened analysis (23 December 2026)

The author-authorized [Phase 3 replication package](phase3/README.md) is now available, including the revised four-stack matrix, recorded rating pairs, clause/version locators, hash comparison, exact-arithmetic analyses, row-bootstrap agreement estimates, and figure-generation code. **Use Phase 3 for the revised manuscript.** Phase 2 and its data remain archived below for historical comparison.

| Revised principal finding | Value |
|---|---:|
| D3 outer-minus-middle (four stacks) | [+0.167, +0.396] |
| D3 outer-minus-middle (EU alone) | [−0.111, +0.306] |
| D4 outer-minus-middle (four stacks) | [−0.340, +0.201] |
| D4 score 3 among resolved records | 0/65 |
| D3 pooled when EU FM12b is downgraded to 1 | [+0.153, +0.382] |

The authors confirm independent human ratings, no AI-generated individual ratings or coding rationales, the EU reassessment completion dates (20 and 21 December 2026), and that prior scores were not available during the reassessment. The private dated declarations and original returned workbooks are not distributed; the archived template labels and checksum discrepancies are retained and documented rather than overwritten. See the [Phase 3 provenance and replication notes](phase3/README.md) for important limitations.

```bash
python -m pip install numpy pandas matplotlib
python phase3/reproduce.py
python phase3/verify_agreement.py
python phase3/make_figures.py phase3
```

### Additional robustness checks (no new coding)

The unchanged Phase 3 matrix is also assessed using parent-mode exclusions, hypothetical one-category adverse score changes, ordinal-scale mappings, joint D3/D4 threshold coverage, and an unrestricted upward-only China omission scenario. All are post hoc; they do not change the recorded ratings. D3 survives every single parent-mode removal but the lower bound reaches zero when FM1, FM2 and FM12 are omitted jointly. Only 8–14 of 72 pairs can meet both score-2 thresholds. See the [additional results and limitations](phase3/README.md#final-analytical-strengthening-same-phase-3-matrix-23-december-2026).

```bash
python phase3/strengthen_analysis.py
python phase3/make_strengthened_figure.py phase3
```

## Historical Phase 2 (retained for reproducibility)

Research materials and computational reproduction for a bounded, failure-mode-based assessment of publicly accessible VLA robot governance. Target venue: *Frontiers in Robotics and AI* (Original Research working draft). Corpus cutoff: **18 December 2026**.

> **Data status — independent human coding (author-confirmed).** Two human coders independently generated their scores and written justifications. The authors clarified on 23 December 2026 that those assessments were subsequently transferred into the archived coding workbooks used for analysis. The public release contains the transcribed ratings and clause-level rationale records. The numerical replay checks the analyses of these records; it is not an independent audit of the conduct of the coding sessions. See [provenance and data availability](phase2/docs/PROVENANCE.md).

## Research question and scope

VLA models connect natural-language instructions and visual observations to physical action. We examine whether selected public governance instruments provide failure-specific technical content and verification criteria across that connection. The revised framework has **12 parent failure modes, 18 submodes, four execution layers and four governance stacks** (EU, US, China, and frontier-laboratory policies; eight coded entries). The fixed reference use case is a public-facing mobile manipulation service robot operating near people, with a frontier-model scope assumption. Licensed ISO/IEC clauses are not quantitatively coded. The corpus is purposive, not a complete regulatory inventory.

| Layer | Scope | Comparison group |
|---|---|---|
| L1 | Foundation model | Outer |
| L2 | Instruction interpretation and safety reasoning | Middle |
| L3 | Action planning and control | Middle |
| L4 | Physical system and human interaction | Outer |

Each of 72 stack–submode pairs has two ordinal dimensions: D3 technical specificity and D4 testability (0–3; U denotes unresolved applicability/interpretation). Parent modes and stacks receive equal weight, splitting parent weights among submodes. U is bounded, not imputed. Identification bounds are not statistical confidence intervals.

### Historical Phase 2 numerical results

| Computational check | Result |
|---|---:|
| Recorded dimension-level scores | 144 (141 numeric, 3 U) |
| Post-calibration pairs in records | 62 |
| Post-calibration D3 / D4 quadratic-weighted inter-coder agreement κ | 0.827 / 0.928 |
| D3 outer − middle (final matrix) | [+0.257, +0.424] |
| D3 strict pre-review uncertainty | [−0.021, +0.875] |
| D3 numeric coder-range uncertainty | [+0.215, +0.625] |
| D3 equal submode weights | [+0.292, +0.468] |
| D3 EU and US subset | [+0.250, +0.333] |
| D3 temporal scenario (three EU rows, four dimension cells across D3/D4) | [+0.236, +0.403] |
| D3 alternative EU machinery scenario | [+0.174, +0.340] |
| D4 outer − middle (final matrix) | [−0.069, +0.056] |
| D4 capped by failure specificity | [+0.104, +0.229] |
| Resolved D4 records at score 3 | 0 of 71 |

The D3 outer-layer advantage is present in the final scoring matrix and the tested pooled scenarios, but not established under strict pre-review bounds. The lowest-scoring execution layer differs across stacks; the D4 direction is scoring-rule dependent, not proof of parity. The absence of a score of 3 is limited to the resolved selected records, not a claim about uncoded instruments, technical standards or actual robot practice.

## Reproduce the four-stack computational audit

Python 3.11 is recommended. From the repository root:

```bash
python -m pip install -r phase2/requirements.txt
python phase2/scripts/reproduce.py
```

The replay reproduces all 120 original numeric bounds, six agreement summary rows (including percentile intervals), and the additional sensitivity sweep. Exact fractional arithmetic fixes four strict pre-review sign flags whose true lower bound is zero; the original notebook CSV remains archived unchanged. It regenerates PDF/PNG figures and outputs under `phase2/generated/`. The agreement replay preserves both pass ratings within each resample; the archived 5,000-resample bootstrap (seed 42) resamples eligible dimension-level pairs, including for the pooled interval, **not complete stack–submode rows**. It does not independently repeat the source collection, legal interpretation, human coding sessions, or physical robot experiments.

For Google Colab, open [the reproducibility notebook](phase2/VLA_Governance_Phase2_Colab.ipynb) in a fresh runtime. It clones this repository and runs the same public replay.

## Repository map

- [phase2/data/](phase2/data/) — publicly released scoring-record extract, clause locators and recorded disagreement evidence; derived from the human coding workbooks; original workbooks are not distributed.
- [phase2/results/](phase2/results/) — exact-arithmetic bounds, recorded agreement replay, additional sensitivity table and audit log.
- [phase2/archive/](phase2/archive/) — original Phase 2 notebook CSV results retained for comparison.
- [phase2/scripts/](phase2/scripts/) — deterministic replay, agreement, sensitivity and figure generation.
- [phase2/figures/](phase2/figures/) — revised vector figures and methodology diagram.
- [phase2/docs/](phase2/docs/) — protocol description, coding guide, data limitations.
- [phase2/manuscript/](phase2/manuscript/) — revised working-draft sections, abstract, conclusion and reference additions. These are not a complete submission-ready LaTeX project.
- [Original five-stack study](docs/DATA_AVAILABILITY.md) — root-level data, results, scripts, and documents from the earlier study are retained unchanged for version provenance.

### Figures

- [Methodology workflow](phase2/figures/VLA_Governance_Methodology.pdf)
- [Figure 1 — recorded governance matrix](phase2/figures/Figure1_VLA_Governance_Matrix.pdf)
- [Figure 2 — contrast and stack-level profiles](phase2/figures/Figure2_VLA_Governance_Contrasts.pdf)

The seven verification tests and the eldercare protective-separation calculation in the discussion are **unvalidated candidate procedures and illustrative calculations**, not operational safety instructions, certification criteria or evidence of hardware experiments.

## Legacy five-stack analysis

The original baseline at the root uses five stacks, 90 stack–submode pairs, 180 dimension records and 192 identification bounds. All 192 older frozen contrasts include zero; it is a different corpus/scoring version, not a contradiction to be silently overwritten.

```bash
python -m pip install -r requirements.txt
python scripts/reproduce.py
```

See the [original data availability statement](docs/DATA_AVAILABILITY.md). Cite repository versions or commit identifiers when using any materials; check the exact legal version and source applicability independently. No new redistribution license is asserted by this update. Privately held workbooks, personal coder metadata, licensed normative clauses and confidential source packets are not published here.
