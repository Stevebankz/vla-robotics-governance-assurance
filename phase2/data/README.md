# Data schema and provenance

Read [the data status and limitations](../docs/PROVENANCE.md) first.
- `final_adjudicated_matrix_4stack.csv` — original 72-row, four-stack score extract. Row_ID uniquely identifies the stack–submode pair. Phase denotes the designated PILOT/BLINDED stage of the supplied protocol; Stack, Layer, Group, Parent, Submode and Submode_Name identify the taxonomy. D3_Score_A/B and D4_Score_A/B record two passes. Final_D3/D4 store the supplied final-matrix decisions; U is unresolved. Final_Temp records S0/S1/NA status used in the archived scoring schema. Adjudicated indicates a flagged row in the recorded review workflow. Source_ID and Clause_Citation fields are the recorded pointers, not independently verified legal evidence.
- `disagreements_audit.csv` — 17 flagged rows of the supplied comparison, with brief source-clause/rationale fields.

Both CSV files preserve the originally supplied values and labels but do not include workbook identities. Do not interpret the repeated practice-labelled data as established independent human inter-rater reliability. The raw workbook/provenance audit is pending.
