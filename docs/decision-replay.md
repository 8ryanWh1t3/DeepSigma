# How a decision closes

[Home](../README.md) · [Repository map](README.md) · [Coherence Index](coherence.md)

An operator changes the catalog at hour five. A separate observer checks the result at hour six. At hour seven the observer records a lesson. Without those final records, the [example](../public_demo/episode.json) stays on hold.

## The 3×3 architecture

Read each row from left to right. It names a layer, the model that defines it and the format or language that represents it.

| Layer | Model | Representation |
|---|---|---|
| Activity | CERPA | [JSON event history](../public_demo/episode.json) |
| Structure | World model | [RDF relationships written in Turtle](../public_demo/world.ttl) |
| Governance | Physics | [Python rules](../public_demo/replay.py) |

**Activity** records the steps in CERPA (Claim → Event → Review → Patch → Apply). In this example, approval comes between Patch and Apply. Verification and a lesson follow. The Apply record tells us when the operator acted. The observation tells us whether it worked.

**Structure** connects the episode to a decision and its grant. In the museum example, the reviewer may approve, the operator may apply the correction and the auditor may verify it. The model also preserves the original goal, owner and evidence basis.

**Governance** supplies rules that other code can call. Here they check whether each actor had the right role, whether the grant was still valid and whether the observer used independent evidence. A successful check gives the reviewer a result. Only an authorized person can approve a real change.

## How the example uses those layers

The diagram below follows the three checks in [the replay code](../public_demo/replay.py). Each answers a different question.

| Name in the replay | What it does in the catalog case |
|---|---|
| ODIN27 | **Is this the right case?** Checks the decision, acceptance, roles and authority window for this workflow. |
| OAK · Organizational Awareness Kernel | **What changed?** Tracks intent, owner and evidence, including changes later reversed. |
| AARC · After-Action Review Center | **Did the fix work?** Checks the sequence of events, independent observation and recorded lesson. |

ODIN27 adapts the checks to a particular workflow. OAK and AARC use the rules in the governance layer to monitor changes and review outcomes.

## What decides the result?

```mermaid
flowchart TD
    A["ODIN27 · Bind case and roles"] --> B["OAK · Record changes"]
    B --> C["AARC · Check decision history"]
    A -->|Invalid| H["HOLD"]
    B -->|Invalid| H
    C -->|Invalid| H
    C -->|Valid| D{"At least two differences at once?"}
    D -->|Yes| R["REVIEW"]
    D -->|No| F["CLOSED"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,B,C input
    class D check
    class H,R flag
    class F pass
    linkStyle default stroke:#436752,stroke-width:2px
```

The checks run in order. The first validation failure puts the case on hold, even when an earlier receipt shows drift. A valid history must meet all of these conditions.

- Times increase strictly. Every record, including the lesson, must fall at or before the earlier of hour 38 and the case deadline. A record at or after grant expiration or revocation fails.
- Approval, application and verification reference the same patch. The grant assigns three distinct roles and the backup must differ from all three.
- The verifier records a positive observation. Its declared source family must differ from every family used through Apply. Changing a source identifier alone cannot establish independence.

This is a synthetic check of declared roles, times and source families. A live deployment would need independent evidence of identity, authority and source provenance.

## Why a return to baseline still matters

The replay compares **intent**, **owner** and **basis**. A receipt's `step` counts changes since the previous receipt. Its `displacement` counts differences from the original claim. A valid case goes to review when any one receipt differs from the original on two or more attributes.

```mermaid
flowchart TD
    A["Claim · Inventory"] --> B["Event · Ticket replaces inventory"]
    B --> C["Review · Same intent"]
    B --> D["Review · Intent also changes"]
    C --> E["Peak distance 1"]
    D --> F["Patch · Original restored"]
    F --> G["Peak distance 2"]
    E --> X["CLOSED"]
    G --> Y["REVIEW"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,B,C,D input
    class E,G check
    class F,X pass
    class Y flag
    linkStyle default stroke:#436752,stroke-width:2px
```

Both paths assume the remaining approval and verification checks pass. On the second path, the patch restores the original values. That leaves the earlier receipt intact.

| Receipt on the second path | Intent | Owner | Basis | Step | Displacement |
|---|---|---|---|---:|---:|
| Claim | restore catalog | curator | inventory | 0 | 0 |
| Event | restore catalog | curator | ticket | 1 | 1 |
| Review | reindex | curator | ticket | 1 | 2 |
| Patch | restore catalog | curator | inventory | 2 | 0 |

This small example illustrates the pyTONNETZ drift rule. It uses the three fields in this fixture and has no dependency on a separate pyTONNETZ installation.

## Inspect all three outcomes

Run [the example](../README.md#run-the-example) to compare a complete history, a missing observation and a return after drift. The [command tests](../tests/test_starter_cli.py) check all three. [Advisory tests](../tests/test_advisory.py) show what happens when a drift warning coincides with missing independent evidence. Distribution of the starter is [paused](../starter/README.md).

See the [regression tests](../tests/test_reconciliation.py) for conflicting acceptance, revoked authority and reused evidence. The [Coherence Index](coherence.md) uses a separate set of measurements across decisions.
