# A deadline and a labor budget

[Diagram guide](diagrams.md) · [Example code](../public_demo/paired_checks.py) · [Tests](../tests/test_paired_checks.py)

A museum tries two ways to process the same poster and etching loan requests. Each workflow gets 12 elapsed minutes per request and 16 staff-minutes for both requests together. Two staff members working together for five minutes spend ten staff-minutes. The clock advances only five minutes.

## Did both workflows meet the limits?

The desk records its hold on time but spends one extra staff-minute. The queue saves labor but records its hold one minute late. Both holds count. The etching request remains unresolved in both workflows.

| Workflow | Poster decision | Etching hold | Total staff-minutes | Why it fails |
|---|---|---|---:|---|
| Desk | Minute 9 | Minute 12 | 10 + 7 = 17 | Over budget |
| Queue | Minute 7 | Minute 13 | 7 + 6 = 13 | Late hold |

```mermaid
flowchart TD
    P["Pair each request across both workflows"] --> C["Count timely and late decisions and holds"]
    C --> B["Sum staff-minutes in each workflow"]
    B --> F{"Missing result, incident or exceeded limit?"}
    F -->|Yes| X["FAIL"]
    F -->|No| H{"Any holds?"}
    H -->|Yes| W["HOLD"]
    H -->|No| A["PASS"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class P,C,B input
    class F,H check
    class X,W flag
    class A pass
    linkStyle default stroke:#436752,stroke-width:2px
```

The report checks the expected request list, so a missing pair cannot disappear from the count. Any exposure, lost referral or unauthorized action in either workflow fails the comparison. A hold recorded at the cutoff meets the reporting deadline. The decision is still missing. A later hold counts once in `all_holds` and also appears in `late_holds`.

Run `python -m public_demo.paired_checks` from the repository root to inspect the synthetic report. These invented times illustrate the accounting. The report cannot authorize an action.
