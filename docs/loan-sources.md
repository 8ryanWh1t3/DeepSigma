# Can the museum submit both loans by minute six?

[Repository map](README.md) · [Diagram guide](diagrams.md) · [Example](../public_demo/loan_sources.py) · [Tests](../tests/test_loan_sources.py)

A bowl and a tile are due at one preparation desk. The museum has enough staff time to review both. A two-minute delay in confirming the tile report can still make the batch late.

Run `python -m public_demo.loan_sources` from the repository root with Python 3.11 or later. The fictional records come from the [exhibition handoff](loan-handoff.md). The desk has no prior bookings. Its deadline is minute 6, one minute before intake. Times are whole minutes.

| Scenario | Result | What changed? |
|---|---|---|
| `objection` | HOLD | At minute 3 the lab still objects to the bowl. Neither curator has accepted yet. |
| `old_confirmation` | HOLD | The journal confirms the objection but lacks the correction. |
| `copied_report` | HOLD | The two tile reports use the same underlying record. |
| `late_return` | HOLD | The desk finishes one minute late. |
| `short_budget` | HOLD | The desk finishes on time, but funding covers only ten minutes. |
| `on_time` | READY | The desk finishes at minute 6 and the budget covers all eleven minutes. |

## Which source can clear the objection?

The lab objects at minute 2 and issues its own correction at minute 4. The [revision history](loan-corrections.md) retains both entries. A confirmation must identify the exact report, including its finding, source, date and predecessor. Confirming the earlier objection again cannot establish that the lab withdrew it.

```mermaid
flowchart TD
    A["Lab objection at 2"] --> C{"Lab cleared objection by cutoff?"}
    B["Revision history"] --> C
    C -->|No| H["Hold for the source"]
    C -->|Yes| M{"Exact active report confirmed?"}
    J["Source journal"] --> M
    M -->|No| H
    M -->|Yes| V["Check independent support"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,B,J input
    class C,M check
    class H flag
    class V pass
    linkStyle default stroke:#436752,stroke-width:2px
```

Only records received by the cutoff count. A later response cannot change the earlier result. Invalid revision chains or unknown receipt times raise an error. Missing or conflicting evidence keeps the batch on hold.

## Are the confirmations independent?

The registry and the lab identify the records behind their findings. Two different senders can still be copying the same record. For each loan, the example requires at least two supporting origins, a distinct underlying record for each active report and a curator separate from those sources. It assumes the supplied identities and timestamps are accurate.

```mermaid
flowchart TD
    A["Registry confirmation"] --> R{"Separate underlying records?"}
    B["Lab confirmation"] --> R
    R -->|No| H["Hold submission"]
    R -->|Yes| G{"Valid through earliest finish?"}
    F["Grant and dated changes"] --> G
    G -->|No| H
    G -->|Yes| C{"Confirmed by acceptance time?"}
    C -->|No| H
    C -->|Yes| P["Check preparation time"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,B,F input
    class R,G,C check
    class H flag
    class P pass
    linkStyle default stroke:#436752,stroke-width:2px
```

Both curators accept at minute 5. Each acceptance must identify the grant and all active reports. Confirmation in that same minute counts. Reviews could run from 7 to 11. A confirmation expiring at 11 or a known revocation effective at 11 blocks submission. Changes received later belong to the handoff check.

## When does the desk run out of time?

The desk can prepare an item as soon as its grant and active confirmations are available. The curator can consider the reports in parallel. Each item needs one minute of preparation. The lab revision adds one more minute for the bowl.

```mermaid
flowchart TD
    A["Tile confirmed at 2"] --> B["Tile 2 to 3"]
    B --> C["Bowl 4 to 6"]
    D["Tile confirmed at 4"] --> E["Both ready at 4"]
    E --> F["Desk finishes at 7"]
    F --> H["Hold submission"]
    C --> G{"Budget covers eleven minutes?"}
    G -->|No| H
    G -->|Yes| P["Ready for handoff checks"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,D input
    class G check
    class H,F flag
    class B,C,E,P pass
    linkStyle default stroke:#436752,stroke-width:2px
```

If both items first become available at minute 4, either order ends at 7. Moving the tile confirmation to minute 2 lets the desk finish at 6. The work still costs **11 staff minutes** in either case. Three minutes at the desk and eight minutes of curator review count once each, even when the reviews overlap.

The output separates `desk_shortfall` from `staff_shortfall`. When an item lacks evidence or acceptance, the desk schedule stays empty and its shortfall is unknown. Staff requirements include all requested reviews and every revision visible at the cutoff.

**READY** means the batch can proceed to [calendar and receipt checks](loan-handoff.md). The example makes no bookings, authenticates no records and approves no loans.

Next, [follow the bowl to Ari's last opening](loan-windows.md). One minute on the calendar can change the result.
