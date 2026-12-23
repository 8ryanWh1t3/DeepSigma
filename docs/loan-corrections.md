# Can a corrected loan still finish on time?

[Repository map](README.md) · [Diagram guide](diagrams.md) · [Example](../public_demo/loan_corrections.py) · [Tests](../tests/test_loan_corrections.py)

A fictional museum wants to lend a linocut to a reading room. Conservation initially objects, then corrects its own report. The curator needs four uninterrupted minutes before the gallery closes at minute 15. Which calendar lets the review finish?

Run `python -m public_demo.loan_corrections` from the repository root. Each row below describes one result in the JSON output. The final two rows are alternative calendars for the same corrected request.

| Replay | Minute | Outcome | Why |
|---|---:|---|---|
| `initial` | 3 | HOLD | The conservation report conflicts with the collections report. |
| `reopened` | 4 | RESERVED | The correction has arrived and the curator is free from 8 to 12. |
| `recorded` | 12 | FEASIBLE | The receipt covers the entire slot and the grant remains active. |
| `fragmented` | 4 | HOLD | Six minutes are free in two openings of three minutes each. |
| `overbooked` | 4 | HOLD | Only one minute remains. The curator needs three more. |

## Who can correct the finding?

At minute 3, collections supports the loan in C1 and conservation objects in R1. At minute 4, conservation sends R2, explicitly replacing R1. A new intake may use R2. Replaying the earlier intake still shows the objection.

```mermaid
flowchart TD
    A["Original report R1"] --> C{"Same source and loan?"}
    B["Correction R2 names R1"] --> C
    C -->|No| H["Hold for reconciliation"]
    C -->|Yes| V{"R1 active and older?"}
    V -->|No| H
    V -->|Yes| P["Keep R1 in history"]
    P --> F["Use R2 at new intake"]
    D["Collections report C1"] --> F

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,B,D input
    class C,V check
    class H flag
    class P,F pass
    linkStyle default stroke:#436752,stroke-width:2px
```

The history keeps every report. A correction must point to a still-active, strictly earlier report from the same origin for the same item and purpose. A missing predecessor, a fork or a duplicate identifier triggers a hold. A new supporting report with no replacement link leaves the objection in force.

## Does the calendar have enough room?

Existing reviews occupy minutes 5 to 8 and 12 to 15. That leaves five free minutes after intake, one before the first review and four between reviews. The example respects all existing reservations and considers the first complete opening.

```mermaid
flowchart TD
    W["Intake to deadline"] --> S["Subtract occupied intervals once"]
    B["Curator calendar"] --> S
    S --> M{"Four free minutes?"}
    M -->|No| X["Hold for capacity"]
    M -->|Yes| T{"Four in a row?"}
    T -->|No| Y["Hold for a longer opening"]
    T -->|Yes| F["Check earliest full opening"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class W,B,S input
    class M,T check
    class X,Y flag
    class F pass
    linkStyle default stroke:#436752,stroke-width:2px
```

An interval ending at minute 8 allows another to start at 8. Overlapping busy intervals count once. The `shortfall` measures the gap between required and total free minutes. Check `longest_opening` as well. A zero shortfall can hide a calendar with no usable slot. These calendar measures precede the separate authority check.

## What makes the receipt count?

The curator must be independent of both sources. The [loan checks](feasibility.md) require at least two distinct supporting origins and a grant covering the reviewer, item and purpose. The grant must remain active through the review and the decision.

```mermaid
flowchart TD
    S["Proposed opening"] --> I{"Grant and findings valid?"}
    A["Independent sources and curator"] --> I
    I -->|No| H["HOLD"]
    I -->|Yes| T{"Review finished?"}
    T -->|No| R["RESERVED"]
    T -->|Yes| M{"Exact receipt by deadline?"}
    M -->|No| H
    M -->|Yes| C{"Evidence unchanged and grant active?"}
    U["Updates through decision"] --> C
    C -->|No| H
    C -->|Yes| F["FEASIBLE"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class S,A,U input
    class I,T,M,C check
    class H flag
    class R,F pass
    linkStyle default stroke:#436752,stroke-width:2px
```

The receipt must match the proposed reviewer, scope and interval. A changed finding during review requires another intake, even if the new report agrees. A revocation received and effective at the decision minute takes precedence. Replaying a later correction cannot repair an earlier failed intake.

This exercise uses declared names as a proxy for identity and a fixed calendar supplied by the caller. It does not authenticate sources, book real staff or authorize a loan.

Next, [screen three loans before intake](loan-intake.md) and see which request gets the last opening on the curator's calendar.
