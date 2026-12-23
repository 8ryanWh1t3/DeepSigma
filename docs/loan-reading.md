# Does the bowl have a cracked rim?

[Repository map](README.md) · [Diagram guide](diagrams.md) · [Example](../public_demo/loan_reading.py) · [Tests](../tests/test_loan_reading.py)

Ari and Bea have [four minutes under one lamp](loan-pair.md) to compare a bowl and a tile. The lab describes the bowl’s rim as “continuous.” A curator writes “unbroken.” At noon, the courier’s unpacking log arrives with one more word, “split.” The museum canceled the courier request three minutes ago. Does the objection still count?

**Yes.** The courier reported the split exactly at the cutoff. The museum counts objections through that minute. The bowl stays on hold.

Run `python -m public_demo.loan_reading` from the repository root with Python 3.11 or newer. Compare `at_noon` and `after_noon`. The only change is the courier’s receipt time.

## Which notes answer the same question?

This fictional example adapts the syntopical reading method in Mortimer J. Adler and Charles Van Doren’s *How to Read a Book*. Start with a common question, find relevant passages and compare the answers in a shared vocabulary. Keep the original words alongside each interpretation so another reader can challenge it.

**What condition did observers report for the bowl’s rim?** Both the object and the feature matter. A split in the tile or the bowl’s foot belongs to another inquiry.

```mermaid
flowchart TD
    N["Note received by this checkpoint"] --> S{"Bowl and rim?"}
    S -->|No| O["Leave for another question"]
    S -->|Yes| P["Retain source, ticket, time and words"]
    P --> T{"Recognized wording?"}
    T -->|Yes| A["Compare intact and crack reports"]
    T -->|No| U["Hold for interpretation"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class N,O,P input
    class S,T check
    class U flag
    class A pass
    linkStyle default stroke:#436752,stroke-width:2px
```

| Origin | Words in the note | Interpretation |
|---|---|---|
| Macro photo | continuous | intact |
| Field sketch | unbroken | intact |
| Unpacking log | split | crack |
| Unpacking log in the `unclear` replay | line | unknown |

The example recognizes four exact terms after adjusting case and whitespace. “Fissure” also means crack here. A phrase like “no split” needs interpretation and remains unknown. The code never searches for a convenient substring.

## Do two reports provide independent support?

In `agreement`, the sketch records a separate observation. In `copy`, the curator used the lab’s photo. Both notes survive in `passages`, but the photo appears only once in `origins_in_support`.

```mermaid
flowchart TD
    L["Lab cites the photo"] --> P["One origin"]
    C{"What did the curator use?"} -->|Same photo| P
    C -->|Separate sketch| S["Another origin"]
    P --> D{"Two active origins support intact?"}
    S --> D
    D -->|No| H["Hold for independent evidence"]
    D -->|Yes| R{"Any objection or unknown?"}
    R -->|Yes| H2["Hold for review"]
    R -->|No| A["Checkpoint clear"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class L,P,S input
    class C,D,R check
    class H,H2 flag
    class A pass
    linkStyle default stroke:#436752,stroke-width:2px
```

A canceled ticket supplies no positive support. Its adverse or unclear wording still needs attention. Any conflict blocks the conclusion, even if twenty independent reports support it. The example trusts the supplied origins and the museum’s item and feature identifiers. It cannot authenticate them.

## What if the courier replies at noon?

Review begins at minute 8 and ends at minute 12. Examine `readings` to see exactly what was known at each checkpoint. A late supporting note cannot repair a missing observation at the start.

```mermaid
flowchart TD
    A["Two independent notes at 8"] --> C["Courier request canceled at 9"]
    C --> T{"Split reported by minute 12?"}
    T -->|Yes| H["Hold and show both accounts"]
    T -->|No| R{"Both readings clear and joint review feasible?"}
    R -->|No| B["Keep the existing hold"]
    R -->|Yes| G["Consistent at noon"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,C input
    class T,R check
    class B,H flag
    class G pass
    linkStyle default stroke:#436752,stroke-width:2px
```

| Replay | What changes | Result at noon |
|---|---|---|
| `agreement` | Photo and sketch agree | CONSISTENT |
| `copy` | Both senders use the photo | HOLD for a second observation |
| `unclear` | The courier writes “line” | HOLD for interpretation |
| `other_item` | The split concerns the tile | CONSISTENT for the bowl’s rim |
| `at_noon` | The courier reports the split at 12 | HOLD for disagreement |
| `after_noon` | The same report arrives at 13 | CONSISTENT as of 12 |

The last result is a historical snapshot. A new inquiry can consider the later report. The original [joint review](loan-pair.md) still checks grants, receipts, calendars and staff time. This reading adds no authority and assumes no labor savings. It never approves a loan.

Next, [compare the notes before submission](loan-preflight.md) and test whether both grants last through noon.
