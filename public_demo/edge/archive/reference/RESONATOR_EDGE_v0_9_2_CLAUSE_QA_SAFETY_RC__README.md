# RESONATOR EDGE v0.9.2
## Clause QA Safety Release Candidate

RESONATOR PS²E compares policy at page, paragraph, sentence, and clause level while separating:

- **Observed** — what the source proves
- **Derived** — what the engine proposes
- **Determined** — what an authorized reviewer accepts

This release closes the four findings raised against v0.9.1:

1. The August interface palette is isolated from Mozilla PDF.js. Vendored renderer code is restored byte-for-byte to the v0.8.3 baseline and uses its original black source-page ink.
2. The adversarial benchmark now reports the always-UNRELATED null baseline.
3. Missed contradictions are severity-ranked; CRITICAL misses fail the safety gate.
4. The clause-boundary ledger now has an isolated append-only validation proof.

## Release posture

**GO** — Week 32 SME clause QA, source verification, checkpoint demonstration, and ontology tuning.

**NO-GO** — production certification. Human review, boundary adjudication, and a larger SME-labeled benchmark remain open.

## Core artifact

- `RESONATOR_EDGE_v0_9_2_CLAUSE_QA_SAFETY_RC.html`

## Excel-only exports

- Complete Workbook — 36 sheets
- SME Review Workbook — 19 sheets
- Analysis Workbook — 14 sheets
- Corpus Workbook — 6 sheets
- Acceptance Workbook — 9 sheets
- Ontology Workbook — 4 sheets

## Current assurance state

| Measure | Result |
|---|---:|
| Documents | 12 |
| Pages | 458 |
| Prescriptive claims | 345 |
| Candidate pairs | 5,751 |
| Findings | 428 |
| Addressable clauses | 350 |
| Source complete | 350 / 350 |
| Semantic frames resolved | 344 / 350 |
| Clauses with any active QA flag | 248 / 350 |
| Unsplit obligations | 19 |
| Risk-bearing clauses pending | 47 |
| Held clauses | 27 |
| Institutionally determined clauses | 0 |

The build does not treat extraction as acceptance.
