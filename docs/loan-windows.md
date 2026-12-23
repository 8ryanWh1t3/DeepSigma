# Can Ari finish the bowl review by noon?

[Repository map](README.md) · [Diagram guide](diagrams.md) · [Example](../public_demo/loan_windows.py) · [Tests](../tests/test_loan_windows.py)

The exhibition opens at noon. At 11:55, Ari has five minutes left and one minute already booked for a vase. Whether Ari can finish the bowl review by noon depends on **which minute** the vase occupies.

Run `python -m public_demo.loan_windows` from the repository root with Python 3.11 or newer. The fictional clock starts at 11:48. Minute 7 is 11:55 and minute 12 is noon. Each row replays a separate scenario.

| Scenario | Result | Deciding fact |
|---|---|---|
| `original` | HOLD | The lab objection is still active at minute 3. |
| `unconfirmed` | HOLD | The journal lacks confirmation of the lab correction. |
| `last_opening` | FEASIBLE | The vase takes minutes 7 to 8, leaving one complete opening. |
| `interrupted` | HOLD | Moving the vase to minutes 9 to 10 leaves two short openings. |
| `two_shortfalls` | HOLD | Ari has three free minutes and the museum can fund only five staff minutes. |
| `late_objection` | HOLD | The lab objects again at noon. The earlier reservation stays in the record. |
| `revoked` | HOLD | A revocation arrives and takes effect at noon. |

## What changed after the first hold?

At minute 2 the lab objects. At minute 4 the lab replaces its own finding. Ari accepts the current reports at minute 5. The [source journal](loan-sources.md) must confirm the exact replacement in time for that acceptance. The registry supplies an independent record. The first screen stays on hold even when the second screen succeeds.

```mermaid
flowchart TD
    A["Lab objection at 2"] --> B["Screen at 3"]
    B --> H["Keep original hold"]
    A --> C["Lab correction at 4"]
    C --> D{"Exact reports confirmed by acceptance?"}
    J["Independent registry record"] --> D
    D -->|No| E["Hold for source evidence"]
    D -->|Yes| S["Screen again at 6"]
    S --> T["Check time and funding"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,B,C,J input
    class D,S check
    class H,E flag
    class T pass
    linkStyle default stroke:#436752,stroke-width:2px
```

An unrelated sender cannot replace the lab's finding. A broken revision chain raises an error. Missing confirmation keeps the request on hold and leaves the calendar estimate unknown.

## Where is the last uninterrupted opening?

Ari needs four consecutive minutes. The replay works backward from the deadline and any earlier known limit on the reports or grant. A review can finish exactly at noon. It must finish **before** any expiry or effective revocation. The replay also works forward to reserve the earliest qualifying interval.

```mermaid
flowchart TD
    A["Review window from 7 to 12"] --> B{"When is the vase booked?"}
    B -->|7 to 8| C["One opening of four minutes"]
    B -->|9 to 10| D["Two openings of two minutes"]
    D --> E["Escalate the interruption"]
    C --> F["Reserve 8 to 12 if funded"]
    F --> G{"Evidence and authority still valid?"}
    G -->|No| H["Hold and retain reservation"]
    G -->|Yes| I{"Receipt matches review and acceptance?"}
    I -->|No| H
    I -->|Yes| K["Feasible review"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,C,D input
    class B,G,I check
    class E,H flag
    class F,K pass
    linkStyle default stroke:#436752,stroke-width:2px
```

For `last_opening`, the earliest start and `latest_start` both equal 8. The replay checks the reports and authority at the start and finish. It keeps a proposed reservation visible even if a later event blocks completion.

## Who needs to act on a shortfall?

The bowl requires one minute of preparation, one for the correction and four for review. The preparation desk must finish by minute 6. The vase is an existing calendar booking outside the bowl's staff budget.

```mermaid
flowchart TD
    A["Bowl needs six staff minutes"] --> B{"Budget covers six?"}
    B -->|No| S["Alert funding owner"]
    C["Vase booked from 7 to 9"] --> D{"Four consecutive minutes free?"}
    D -->|No| V["Alert calendar owner"]
    S --> H["Hold without reserving"]
    V --> H
    B -->|Yes| J["Check all constraints together"]
    D -->|Yes| J
    J -->|Any gap| H
    J -->|All clear| P["Reserve and verify"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,C input
    class B,D,J check
    class S,V,H flag
    class P pass
    linkStyle default stroke:#436752,stroke-width:2px
```

In `two_shortfalls`, the budget is one minute short and the calendar is one minute short. The two measurements describe the same request. Adding them would overstate the work. In `interrupted`, the calendar shortfall is zero, yet the longest opening is only two minutes. Check both `capacity.longest_opening` and `escalations`.

This example assumes the supplied identities and times are accurate. It records proposed actions locally, sends no alerts, changes no calendar and approves no loan.

Next, [compare the glazes on the bowl and tile](loan-pair.md). Ari, Bea and the lamp must be available together.
