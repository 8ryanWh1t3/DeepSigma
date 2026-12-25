# RESONATOR QA Metric Definitions

| Metric | Definition |
|---|---|
| Critical semantic uncertainty | Clause has high uncertainty in the semantic frame after ordinary source/context dependencies are separated. |
| High uncertainty incl. source/context | Clause is affected by critical semantic uncertainty, OCR source, or inherited-context dependence. |
| Any active uncertainty flag | Clause carries at least one active QA flag of any type. |
| Context/source dependency | Clause depends on inherited paragraph context or OCR-derived source text. |
| Unsplit obligation | Clause segmentation detects multiple operative obligations that may require separate addressable clauses. |
| Held clause | Latest frame or QA disposition prevents advancement until review. |
| Risk-bearing clause | Clause participates in a relationship or uncertainty condition requiring human attention. |
| Human determined | Authorized reviewer has advanced the clause to C6 with preserved event history. |

These metrics are intentionally non-substitutable. A low critical-semantic count does not imply that context, source, boundary, or human-review work is complete.
