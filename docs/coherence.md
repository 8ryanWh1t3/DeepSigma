# When can we report a Coherence Index?

[Home](../README.md) · [Repository map](README.md) · [Decision replay](decision-replay.md)

A closed catalog case tells us what happened in one decision. To measure organizational coherence we need eight measurements from the same group of decisions, world model and reporting window. The [CI8 scorer](../public_demo/ci8.py) takes those measurements separately.

```mermaid
flowchart TD
    A["Eight measurements"] --> G{"Complete and valid?"}
    B["Shared scope"] --> G
    C["Evidence IDs"] --> G
    G -->|No| H["WITHHELD · Reasons"]
    G -->|Yes| W["Apply fixed weights"]
    W --> T["MEASURED · Score out of 100"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,B,C input
    class G,W check
    class H flag
    class T pass
    linkStyle default stroke:#436752,stroke-width:2px
```

## A worked example

After the [starter setup](../README.md#run-the-replay), run `python -m public_demo ci8` for both outcomes. Add `--json` to see the inputs, weights, normalized scores and reasons for withholding a total.

The [synthetic test data](../tests/test_reconciliation.py) yields **84.5 out of 100**. The ceilings below illustrate a policy. A change in policy can change the result.

| Dimension | Example measurement | Weight | Score | Contribution |
|---|---|---:|---:|---:|
| Drift velocity | 2 / 10, ceiling 1 | 20% | 80 | 16 |
| Decision coverage | 9 / 10 | 15% | 90 | 13.5 |
| Assumption health | 8 / 10 | 15% | 80 | 12 |
| Contradiction rate | 1 per 1,000, ceiling 10 per 1,000 | 15% | 90 | 13.5 |
| Provenance coverage | 10 / 10 | 10% | 100 | 10 |
| Loop closure | 8 / 10 | 10% | 80 | 8 |
| Patch latency | 6 / 2, ceiling 10 | 10% | 70 | 7 |
| Calibration | 1 summed squared error / 10 resolved forecasts | 5% | 90 | 4.5 |
| **Total** | | **100%** | | **84.5** |

For coverage, health and closure, the score is the percentage achieved. For drift velocity, contradiction rate and patch latency, the score falls from 100 to zero as the rate reaches its ceiling. Calibration subtracts the mean squared binary forecast error from one and multiplies by 100.

## Missing evidence

Each dimension needs a scope, a complete collection flag, evidence identifiers and valid numbers. The function checks the identifiers supplied by the caller. It cannot authenticate the underlying records.

Remove patch latency or supply it for another reporting window and the result becomes `WITHHELD`. The total is `None`. Valid dimension scores remain visible alongside the problems. The weights stay fixed.

## Reading older reports

| Formula | Scope | With no data |
|---|---|---|
| [organizational_ci_8_v1](../public_demo/ci8.py) | Eight organizational dimensions | Total withheld |
| [core_diagnostic_4_legacy](../OPENSHELL/src/core/scoring.py) | Four historical Core dimensions | 52.5 with four labeled fallbacks |

Keep the two series separate. A legacy fallback of 52.5 gives no evidence about organizational coherence. Neither formula grants approval or permission to apply a change.
