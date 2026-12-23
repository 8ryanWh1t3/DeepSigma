# Can the museum finish its loan review?

[Repository map](README.md) · [Diagram guide](diagrams.md) · [Example](../public_demo/feasibility.py) · [Tests](../tests/test_feasibility.py)

A fictional museum wants to lend an etching. At minute 2 the registrar needs five uninterrupted minutes to review it. The gallery needs an answer by minute 12. Run `python -m public_demo.feasibility` from the repository root to compare two possible endings.

## Does the grant cover the request?

The reviewer must already have authority at intake. A grant received later cannot justify an earlier reservation. This example tracks one grant. An empty revocation list means the check found none. A missing list leaves authority unknown.

```mermaid
flowchart TD
    L["Loan request"] --> S{"Same item, purpose and reviewer?"}
    G["Grant on file at intake"] --> S
    S -->|No| H["Hold request"]
    S -->|Yes| A{"Active at intake?"}
    R["Known revocations"] --> A
    A -->|No or unknown| H
    A -->|Yes| E["Check findings"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class L,G,R input
    class S,A check
    class H flag
    class E pass
    linkStyle default stroke:#436752,stroke-width:2px
```

## Are the findings independent?

Collections and conservation each support the loan. The example uses declared origins as a proxy for independence. It folds case and whitespace when comparing names. Even a dissenting copy triggers a hold. Check the findings at intake and again at decision time using only records received by each checkpoint.

```mermaid
flowchart TD
    F["Findings received so far"] --> V{"Complete and in scope?"}
    V -->|No| H["Hold for review"]
    V -->|Yes| D{"Any dissent?"}
    D -->|Yes| H
    D -->|No| N{"Two or more distinct origins?"}
    N -->|No| H
    N -->|Yes| W["Check reviewer time"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class F input
    class V,D,N check
    class H flag
    class W pass
    linkStyle default stroke:#436752,stroke-width:2px
```

## Will the full review fit?

Use one opening known at intake. Start at the later of intake and availability. The review may finish exactly at the deadline or end of the opening. It must finish strictly before grant expiry and any known revocation. The same limits on time and authority apply at the decision.

```mermaid
flowchart TD
    W["Opening from 7 to 12"] --> T{"Full review fits?"}
    G["Deadline 12, grant expires at 13"] --> T
    T -->|No| H["HOLD"]
    T -->|Yes| S["RESERVED from 7 to 12"]
    S --> D{"On time with matching receipt?"}
    D -->|No| H
    D -->|Yes| A{"Grant and findings still valid?"}
    R["Updates through decision"] --> A
    A -->|No| H
    A -->|Yes| Y["FEASIBLE"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class W,G,R input
    class T,D,A check
    class H flag
    class S,Y pass
    linkStyle default stroke:#436752,stroke-width:2px
```

At minute 12 a receipt matching the reviewer, scope and full interval yields `FEASIBLE` if nothing changed. A revocation received and effective at that same minute takes precedence and yields `HOLD`. This simulation books no staff time and grants no permission to lend. [Paired timing checks](paired-checks.md) separately compare recorded outcomes and staff effort.

Try [a corrected loan with a busy curator](loan-corrections.md) to see how an explicit source correction changes a later intake and why six free minutes may be too little for a four-minute review.
