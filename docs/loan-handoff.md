# Two loans for one exhibition

[Repository map](README.md) · [Diagram guide](diagrams.md) · [Example](../public_demo/loan_handoff.py) · [Tests](../tests/test_loan_handoff.py)

A museum wants to borrow a bowl and a tile. Each review needs four minutes between intake at minute 7 and the deadline at minute 12. The lab has corrected its report on the bowl. Can the two curators still complete the handoff?

For the earlier step, [check the sources and preparation desk](loan-sources.md) before the museum submits either loan.

Run `python -m public_demo.loan_handoff` from the repository root with Python 3.11 or later. The example uses fictional records, makes no bookings and grants no authority.

| Scenario | Result | What to check |
|---|---|---|
| `old_acceptance` | HOLD | Ari accepted the superseded bowl report. |
| `same_curator` | HOLD | One curator cannot fit eight minutes of review into five. |
| `short_budget` | HOLD | Both calendars fit, but the batch costs one minute more than funded. |
| `accepted` | FEASIBLE | Ari and Bea each finish at minute 11 with matching receipts. |
| `revoked` | HOLD | The bowl grant ends at minute 11. The tile review remains valid. |

## Which report did Ari accept?

The lab initially objects at minute 2. At minute 4 it files a dated correction that explicitly replaces its own report. The original objection remains in the history. The registry supplies the second independent finding.

```mermaid
flowchart TD
    H["Lab objection at 2"] --> C["Lab correction at 4"]
    C --> V["Active lab report"]
    V --> S{"Both sources support the loan?"}
    R["Registry report"] --> S
    S -->|No| X["Hold the handoff"]
    S -->|Yes| A{"Did Ari accept this version?"}
    G["Grant and dated acceptance"] --> A
    A -->|No| X
    A -->|Yes| P["Check both calendars"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class H,C,V,R,G input
    class S,A check
    class X flag
    class P pass
    linkStyle default stroke:#436752,stroke-width:2px
```

At screening, minute 6, an acceptance from minute 3 still refers to the old report. The corrected example uses an acceptance from minute 5. Each acceptance identifies the exact grant and the complete active reports in key order. The reviewer must have received them by the time of acceptance. Reports must remain unchanged through intake.

The [source history rules](loan-corrections.md) reject invalid revision chains. Malformed inputs raise an error. Valid records with unresolved disagreements stay on hold.

## Can the curators share the work?

The two reviews would take eight minutes on a single calendar. In the successful example, each loan has a separate named curator with a matching grant and acceptance. Ari and Bea can work concurrently from minute 7 to 11. An idle curator cannot take another curator's assigned review without a new assignment.

```mermaid
flowchart TD
    B["Bowl and tile"] --> D{"Who is assigned?"}
    D -->|Ari alone| T["Eight minutes in a five-minute window"]
    T --> X["Hold the handoff"]
    D -->|Ari and Bea| P["Four minutes each in parallel"]
    P --> F{"Enough staff minutes?"}
    L["Two prep plus one correction"] --> F
    F -->|Ten| X
    F -->|Eleven| Y["Replay both reviews"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class B,T,P,L input
    class D,F check
    class X flag
    class Y pass
    linkStyle default stroke:#436752,stroke-width:2px
```

The batch needs **11 staff minutes**. Preparation costs one minute per item. Each revision received through intake costs one more minute, including superseded revisions. The two reviews cost eight minutes even when they overlap. The output reports the full requirement, including work left unreserved. A budget shortfall appears in `staff_shortfall` separately from item-level `holds`.

The [queue solver](loan-queue.md) checks up to eight items per curator. This example starts with empty calendars and fixed assignments. If any item fails intake or the shared budget falls short, the entire batch waits. No partial schedule is issued.

## What happens when the grant ends?

The revocation arrives and takes effect exactly when Ari finishes. The schedule stays visible. Bea's receipt remains valid, but the exhibition handoff requires both reviews.

```mermaid
flowchart TD
    S["Planned interval"] --> G{"Grant and reports valid at start?"}
    G -->|No| H["Hold the handoff"]
    G -->|Yes| F{"Still valid at finish?"}
    R["Dated changes"] --> G
    R --> F
    F -->|No| H
    F -->|Yes| M{"All receipts match?"}
    M -->|No| H
    M -->|Yes| P["Record feasible handoff"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class S,R input
    class G,F,M check
    class H flag
    class P pass
    linkStyle default stroke:#436752,stroke-width:2px
```

The receipt must match the acceptance, item, purpose, curator and whole interval. A later change cannot revise the original budget or schedule. A new correction during review calls for a fresh intake. The example assumes the supplied identities and timestamps are accurate. It does not authenticate the records or approve a loan.
