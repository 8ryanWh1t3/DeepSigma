# Do the bowl and tile match under the same light?

[Repository map](README.md) · [Diagram guide](diagrams.md) · [Example](../public_demo/loan_pair.py) · [Tests](../tests/test_loan_pair.py)

Ari and Bea need four uninterrupted minutes to compare two glazes side by side. Ari examines the bowl, Bea examines the tile and both need the same lamp. A photographer has the lamp until 11:56. The gallery opens at noon.

Run `python -m public_demo.loan_pair` from the repository root with Python 3.11 or newer. The clock starts at 11:48. Minute 7 is 11:55 and minute 12 is noon. Each scenario is a separate replay. Only `together` finishes successfully.

## What must the lab correct before intake?

At minute 2 the lab objects to the bowl. The first screen at minute 3 records that objection. The lab issues a replacement at minute 4. Its original finding remains in the [source journal](loan-sources.md). The curator must accept the exact confirmed revision before the new screen at minute 6.

```mermaid
flowchart TD
    A["Lab objects at 2"] --> B["Hold at 3"]
    A --> C["Lab corrects its report at 4"]
    C --> D{"Exact revision confirmed?"}
    D -->|No| H["Hold the pair"]
    D -->|Yes| E{"Independent records accepted by each curator?"}
    F["Registry and lab records"] --> E
    E -->|No| H
    E -->|Yes| G["Use the prepared records at 6"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,C,F input
    class D,E check
    class B,H flag
    class G pass
    linkStyle default stroke:#436752,stroke-width:2px
```

Inspect `first_screen` and `unconfirmed`. Even a corrected report leaves the pair on hold if the journal confirms only the old version. In `together`, one preparation desk processes the tile from 2 to 3 and the corrected bowl from 4 to 6. The reservation uses those same records. Two minutes of preparation, one correction and two four-minute reviews cost **eleven staff minutes**.

## When are all three calendars free?

In `staggered`, Ari and the lamp are free from 8 to 12. Bea is free from 7 to 11. Each has four minutes available. Their common opening lasts only three minutes.

```mermaid
flowchart TD
    A["Ari free from 8 to 12"] --> D["Common opening starts at 8"]
    C["Lamp free from 8 to 12"] --> D
    D --> H{"When must Bea leave?"}
    H -->|At 11| E["Three minutes together"]
    E --> F["Keep both items on hold"]
    H -->|At 12| I["Four minutes together"]
    I --> G["Check the staff budget"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,C,D input
    class H check
    class E,F flag
    class I,G pass
    linkStyle default stroke:#436752,stroke-width:2px
```

In `together`, Bea has no competing booking. The four-minute opening ends exactly at noon. The review may finish at the deadline. A confirmation or grant expiring at that instant cannot support it.

## Which shortage needs attention?

The example checks the time available and the cost independently. Compare `staggered`, `underfunded` and `both_gaps`. Giving the museum another funded minute leaves the three-minute overlap unchanged.

```mermaid
flowchart TD
    A["Ready pair"] --> B{"Common opening?"}
    A --> C{"Eleven minutes funded?"}
    B -->|No| D["Alert calendar owner"]
    C -->|No| E["Alert funding owner"]
    D --> F["Hold without a booking"]
    E --> F
    B -->|Yes| G{"Both checks passed?"}
    C -->|Yes| G
    G -->|No| F
    G -->|Yes| H["Reserve both reviews together"]
    H --> I{"Reports, grants and receipts still match?"}
    I -->|No| J["Hold and retain booking history"]
    I -->|Yes| K["Feasible comparison"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,H input
    class B,C,G,I check
    class D,E,F,J flag
    class K pass
    linkStyle default stroke:#436752,stroke-width:2px
```

| Scenario | Longest common opening | Staff budget | Result |
|---|---:|---:|---|
| `together` | 4 | 11 | FEASIBLE with both receipts for 8 to 12 |
| `staggered` | 3 | 11 | HOLD for a calendar change |
| `underfunded` | 4 | 10 | HOLD for a funding decision |
| `both_gaps` | 3 | 10 | HOLD with both issues recorded |
| `late_objection` | 4 | 11 | HOLD when a new lab objection arrives at noon |
| `revoked` | 4 | 11 | HOLD when Bea loses authority at noon |

The last two scenarios keep the proposed reservation visible. A later event can block the result without rewriting the earlier plan. The replay assumes the supplied records and calendars are accurate. It sends no alerts, makes no external bookings and approves no loan.

Next, [compare three descriptions of the bowl](loan-reading.md). The courier replies just as the review ends.
