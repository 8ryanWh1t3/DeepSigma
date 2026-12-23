# The lamp can wait

[Repository map](README.md) · [Diagram guide](diagrams.md) · [Example](../public_demo/loan_queue.py) · [Tests](../tests/test_loan_queue.py)

At minute 6, a curator has a two-minute lamp review and two urgent requests. The seal and textile each need three uninterrupted minutes by minute 13. The lamp is due at 18. A registrar asks to put the lamp first.

Run `python -m public_demo.loan_queue` from the repository root. The example uses fictional records and the Python standard library. It creates no bookings and grants no authority.

## Can the lamp go first?

With the lamp first, either urgent review fits on its own. Both would need six minutes in a five-minute opening. Moving the lamp behind them lets all three finish early.

```mermaid
flowchart TD
    A["Three requests at minute 6"] --> B{"Which review goes first?"}
    B -->|Lamp| C["Lamp from 6 to 8"]
    C --> D["Five minutes left by 13"]
    T["Two urgent reviews need six minutes"] --> E{"Can both finish?"}
    D --> E
    E -->|No| H["Reject lamp first"]
    B -->|Seal| S["Seal and textile from 6 to 12"]
    S --> L["Lamp from 12 to 14"]
    L --> P["All three fit"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,C,D,T input
    class B,E check
    class H flag
    class S,L,P pass
    linkStyle default stroke:#436752,stroke-width:2px
```

| Example | Lamp request | Proposed intervals | Recorded outcome |
|---|---|---|---|
| `one_urgent` | FIRST | Lamp 6–8, seal 8–11 | Plan only |
| `two_urgent` | LATER | Seal 6–9, textile 9–12, lamp 12–14 | Three matching reviews |
| `revoked` | LATER | Same intervals | Seal on hold after revocation |

The full group costs 11 staff minutes. All three preparation minutes have already been spent before intake. The remaining eight pay for the reviews. Fixed bookings use calendar space and have their own funding. An item on hold still carries its preparation cost.

## When must the first review start?

Work backward. The last urgent review can begin at 10 and finish at 13. The other must begin by 7. A lamp ahead of both would have to begin by 5, before intake. The output field `latest_if_first` therefore lists only the seal and textile, each with a last start of 7.

```mermaid
flowchart TD
    G["Try each first item"] --> R{"Any reviews after it?"}
    R -->|Yes| S["Find latest start of remaining group"]
    S -->|No order fits| X["Drop this choice"]
    S -->|Fits| F["Use earlier finish limit"]
    R -->|No| F
    A["Deadline and authority limits"] --> F
    F --> B["Fit full review before limit"]
    C["Fixed bookings"] --> B
    B --> Q{"Start at or after intake?"}
    Q -->|No| X
    Q -->|Yes| P["Keep choice and last start"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class G,S,A,F,B,C input
    class R,Q check
    class X flag
    class P pass
    linkStyle default stroke:#436752,stroke-width:2px
```

The [intake screen](loan-intake.md) checks the supplied records at minute 4 and again at 6. The scheduler considers eligible items by their latest permitted finish, breaking ties by name. A finish may equal the deadline. It must precede grant expiry and any revocation known at intake.

Each time the curator adds an item, the group must fit both the staff budget and the shared calendar. If either test fails, the new item stays on hold. The algorithm checks alternative orders for each group and remembers the result for each subset. It gives the requested item first place only if the whole accepted group still fits. Otherwise it picks the first feasible choice in priority order and starts as early as possible.

This search covers up to eight requests at one intake with one named curator. It preserves priority even when dropping an urgent review could let more items through. The [tests](../tests/test_loan_queue.py) independently enumerate minute-by-minute placements for 135 combinations of durations and calendars.

## Does the reservation still count?

In `revoked`, the curator receives a revocation at minute 9, effective immediately. The seal's original reservation remains in the record. Even a matching receipt cannot make the review valid at its finish.

```mermaid
flowchart TD
    P["Reserved interval"] --> S{"Evidence and grant valid at start?"}
    S -->|No| H["Hold and preserve the plan"]
    S -->|Yes| R["Review for the full interval"]
    R --> F{"Still valid at finish?"}
    E["Dated reports and revocations"] --> S
    E --> F
    F -->|No| H
    F -->|Yes| M{"Scope and interval match receipt?"}
    M -->|No| H
    M -->|Yes| A["Record feasible review"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class P,R,E input
    class S,F,M check
    class H flag
    class A pass
    linkStyle default stroke:#436752,stroke-width:2px
```

The replay checks each reserved slot using only records visible at that checkpoint. A revised report requires a [fresh review](loan-corrections.md). Later events cannot rewrite the original schedule or give its time to another item retroactively. A feasible result describes this synthetic review only.

For two named curators sharing one staff budget, follow the [exhibition handoff](loan-handoff.md).
