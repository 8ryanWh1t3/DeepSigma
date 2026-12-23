# Can Ari save the last four minutes?

[Repository map](README.md) · [Diagram guide](diagrams.md) · [Example](../public_demo/loan_preflight.py) · [Tests](../tests/test_loan_preflight.py)

Ari needs one minute to check stock and four minutes with Bea to inspect the bowl and tile. A photographer has the only lamp from minute 7 to 8. The loans are due at minute 12, noon. A stock check at minute 9 cuts the only shared opening in two.

**Move the stock check to minute 7.** The photographer can use the lamp while Ari counts stock. Both curators can then spend the four minutes from 8 to 12 on the inspection. The museum still owes every minute of work.

Run `python -m public_demo.loan_preflight` from the repository root with Python 3.11 or newer. Compare `fixed` and `flexible`. This fictional replay also moves the [comparison of source notes](loan-reading.md) ahead of submission.

## Which notes arrived before submission?

At minute 5 both curators check the records. The museum submits at minute 6. A lab photo describes the bowl's rim as "continuous." A separate field sketch says "unbroken." A copy of the photo would leave only one observation.

```mermaid
flowchart TD
    A["Photo and sketch at minute 5"] --> B{"Independent support?"}
    B -->|No| H["Hold for evidence"]
    B -->|Yes| C{"Conflicting or unclear wording?"}
    C -->|Yes| D["Keep both accounts for review"]
    C -->|No| S{"Still clear at minute 6?"}
    S -->|No| H
    S -->|Yes| G["Reading complete"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A input
    class B,C,S check
    class H,D flag
    class G pass
    linkStyle default stroke:#436752,stroke-width:2px
```

In `late_sketch`, the sketch arrives at minute 6. The two reports agree at submission, but the earlier check had only one source. Inspect `preflight` and `submission` to see both snapshots. In `early_warning`, the courier reports a split at minute 5. Canceling the request at the same minute leaves the objection in view.

## How long must authority last?

Each curator must have accepted the active reports under the correct grant by the start of the check. The lab's corrected report needs its own [source confirmation](loan-sources.md). At submission, the museum compares the first available joint finish with the grant, revocation and confirmation dates it already knows.

```mermaid
flowchart TD
    A["Grant and confirmed reports"] --> B{"Accepted at both checks?"}
    B -->|No| H["Hold for the named curator"]
    B -->|Yes| C{"Authority and evidence cover the finish?"}
    C -->|No| D["Stop before reserving time"]
    C -->|Yes| E["Protect a feasible opening"]
    E --> F{"Receipts match and checks still pass?"}
    F -->|No| R["Keep the reservation history and hold"]
    F -->|Yes| G["Consistent at completion"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,E input
    class B,C,F check
    class H,D,R flag
    class G pass
    linkStyle default stroke:#436752,stroke-width:2px
```

Both revocations below take effect at noon. Changing when the notice arrives changes what the curators could have planned.

| Replay | What the curators know at minute 6 | Record at noon |
|---|---|---|
| `known_revocation` | Notice arrived at 5 | HOLD before reserving the lamp |
| `late_revocation` | Notice is still in transit | HOLD with the 8 to 12 reservation preserved |
| `at_noon` | No grant issue | HOLD after the courier reports a split at 12 |

Finishing at the loan deadline is timely. A grant or confirmation that expires at that same instant cannot support the decision. The [joint review](loan-pair.md) checks the actual receipts and the source reading runs again at both ends of the review.

## Where does the stock check fit?

The desk prepares the tile from 2 to 3 and the bowl from 4 to 6. Ari and Bea each spend a separate minute on the preflight from 5 to 6. If either is busy then, the replay stops before scheduling stock or inspection.

```mermaid
flowchart TD
    A["Count all staff minutes"] --> B{"Budget and preparation fit?"}
    B -->|No| H["Report the shortfall"]
    B -->|Yes| F{"Stock time fixed?"}
    F -->|Yes| T{"Ari free at that minute?"}
    T -->|No| X["Hold for calendar changes"]
    T -->|Yes| V["Reserve the stock minute"]
    V --> J{"Four minutes together under the lamp?"}
    F -->|No| J
    J -->|No| X
    J -->|Yes| K{"Stock covered outside the review?"}
    K -->|No| X
    K -->|Yes| G["Replay both reviews"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,V input
    class B,F,T,J,K check
    class H,X flag
    class G pass
    linkStyle default stroke:#436752,stroke-width:2px
```

In `stock_conflict`, Ari already has a booking from minute 7 to 8. The lamp is still free from 8 to 12. A fixed stock check at 7 would double-book Ari, so the desk holds the request before reserving the lamp.

| Work | Staff minutes |
|---|---:|
| Prepare both items and correct the lab report | 3 |
| Check the evidence and grants in parallel | 2 |
| Check stock | 1 |
| Inspect both loans together for four minutes | 8 |
| **Total** | **14** |

The flexible stock check can use any single free minute on Ari's calendar between intake and the bowl deadline. Every possible inspection consumes four of those minutes. The planner takes the earliest shared opening and looks for one remaining minute. A task with its own narrower deadline would need a different search.

Both calendars fit in `short_budget`, but 13 staff minutes leave a one-minute deficit. The replay makes no booking and grants no permission to approve a loan.
