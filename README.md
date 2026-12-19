# Governance assurance for Vision–Language–Action robots

Reproducibility materials for a **bounded comparative evidence study** of robotics and frontier-AI governance, with a source cutoff of **18 December 2026**.

## Research design

A hierarchical taxonomy contains 12 parent failure modes and 18 submodes in four execution layers. Five governance stacks (EU, US, China, ISO/IEC and frontier-lab voluntary frameworks) yield 90 source-stack/submode combinations and 180 D3/D4 dimension records. D3 means *technical specificity* and D4 *testability*, each defined ordinally from 0 to 3. The comparison is the equally weighted **outer layers (L1/L4) minus middle layers (L2/L3)**.

**Do not interpret the matrix's missing values as verified regulatory absence.** Conditional evidence is assessed under a reference robot scenario. Existing numerical provision-level candidates are lower-bound information only; no unconditional exact scores were established. Bounds are identification intervals, **not confidence intervals**. Across all 192 frozen post-validation comparisons, zero is contained in the interval; the original direction-of-gap hypothesis is unresolved.

## Reproduce the reported bounds

```bash
python -m pip install -r requirements.txt
python scripts/reproduce.py
```

This checks all 192 frozen intervals against the committed results, with numerical tolerance `1e-9`. It does **not** reproduce source collection, web retrieval, or paid AI adjudication. Those stages involved versioned source documents, manual assessment, and human source validation.

## Public materials

- `data/governance_matrix.csv`: 180 governance dimension records, with conditional assessment and missingness fields.
- `data/empirical_associations.csv`: 29 source/submode associations, with 21 direct and 8 adjacent classifications; direct does **not** necessarily mean physical hardware validation.
- `results/identification_bounds.csv`: all 192 resulting sensitivity bounds.
- `scripts/reproduce.py`: deterministic replay and assertions.
- `docs/enhancement_dispositions.csv`: 50 enhancements, including 32 explicitly documented limitations.
- `docs/DATA_AVAILABILITY.md`: public versus restricted audit materials, methodological provenance and redistribution limitations.

## Critical limitations

The corpus is bounded rather than an exhaustive jurisdiction-wide survey. Applicability and instrument force vary; catalog abstracts and draft roadmaps do not establish binding obligations. The researcher personally verified 22 previously disputed AI-assisted judgments; this was **not** independent blinded human inter-rater validation. Other agreements remain provisional. The public package omits personal reviewer records, raw model outputs, scraped third-party documents and passages that have not been approved for republication.

This code/data package is **not yet a formally archived immutable release or independently audited reproduction**. For manuscript citation, cite a tagged version or an archival DOI after the release is finalized.
