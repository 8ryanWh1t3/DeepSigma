# Three loans, one curator

[Repository map](README.md) · [Diagram guide](diagrams.md) · [Example](../public_demo/loan_intake.py) · [Tests](../tests/test_loan_intake.py)

A fictional museum screens a chart, a fan and a plate before intake at minute 6. The curator already has a scroll review from minute 10 to 12. A paper lab corrects its objection to the fan at minute 5. Who gets the opening after the scroll?

Run `python -m public_demo.loan_intake` from the repository root. Each row is a separate plan for the same calendar. Times in the item columns are proposed review intervals.

| Plan | Screen | Staff budget | Chart | Fan | Plate | Planned minutes |
|---|---:|---:|---|---|---|---:|
| `early` | 4 | 13 | 6–10 | HOLD, objection | 12–15 | 10 |
| `corrected` | 5 | 13 | 6–10 | 12–15 | HOLD, too little time | 10 |
| `tight` | 5 | 9 | 6–10 | HOLD, budget | HOLD, budget | 7 |

## Which reports count before intake?

At minute 4, the catalog and the paper lab disagree about the fan. The lab's [explicit correction](loan-corrections.md) arrives in time for a new screen at minute 5. It cannot change the earlier result. Even a new report agreeing with the old one changes the evidence and requires fresh screening.

```mermaid
flowchart TD
    R["Reports received by screen"] --> S{"Two independent sources agree?"}
    S -->|No| H["Hold for another screen"]
    S -->|Yes| G{"Grant active through earliest finish?"}
    A["Grant and known revocations"] --> G
    G -->|No| H
    G -->|Yes| C{"Same evidence at intake?"}
    I["Reports received by intake"] --> C
    C -->|No| H
    C -->|Yes| P["Check actual opening and grant"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class R,A,I input
    class S,G,C check
    class H flag
    class P pass
    linkStyle default stroke:#436752,stroke-width:2px
```

The [grant check](feasibility.md) binds the curator, item and purpose. The screen considers only records received by that minute. Intake checks again for a revocation or expiry through the actual finish. The example uses declared names as a proxy for identity.

## Which request gets the last opening?

The corrected plan considers the chart, fan and plate in deadline order, breaking ties by item name. The chart needs four minutes by 11. The fan and plate each need three minutes, by 15 and 17 respectively.

```mermaid
flowchart TD
    C["Chart from 6 to 10"] --> O["Next opening starts at 12"]
    B["Scroll from 10 to 12"] --> O
    O --> F{"Fan eligible and funded?"}
    F -->|Yes| L["Protect fan from 12 to 15"]
    L --> H["Plate short by one minute"]
    F -->|No| P{"Plate eligible and funded?"}
    P -->|Yes| S["Protect plate from 12 to 15"]
    P -->|No| T["Leave opening free"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class C,B,O input
    class F,P check
    class H,T flag
    class L,S pass
    linkStyle default stroke:#436752,stroke-width:2px
```

Only a full, funded review uses an opening. Earlier reservations stay fixed throughout that plan. The first available opening is deterministic. A different order might fit more work. The [museum queue](loan-queue.md) tests alternative orders before committing to the first review.

## Where do the staff minutes go?

Preparation costs one staff minute per request in this example, including each hold. Reviews require ten more minutes across all three loans. The existing scroll booking consumes calendar time and has a separate budget.

```mermaid
flowchart TD
    A["Preparation for all items"] --> W["Full workload"]
    R["All requested reviews"] --> W
    W --> D{"Above budget?"}
    D -->|Yes| G["Report the funding gap"]
    D -->|No| Z["No funding gap"]
    A --> T["Planned minutes"]
    S["Reserved reviews only"] --> T
    W --> U["Unreserved work"]
    T -->|Subtract| U

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,R,S,W input
    class D check
    class G,U flag
    class Z,T pass
    linkStyle default stroke:#436752,stroke-width:2px
```

The corrected plan has enough funding for all 13 minutes, yet leaves three review minutes unscheduled. The tight plan has a four-minute budget gap. It plans seven minutes and leaves six review minutes unscheduled. Work on hold stays visible in `unreserved_reviews`. Preparation already incurred still counts if it alone exceeds the budget.

This simulation accepts supplied preparation times. It measures no actual savings, books no staff and grants no permission. A proposed slot still needs a [matching receipt and final check](loan-corrections.md#what-makes-the-receipt-count).
