# Evidence for closure and release

[Home](../README.md) · [Repository map](README.md) · [Decision replay](decision-replay.md)

## What closes the catalog case?

In [DEMO-01](../public_demo/episode.json), the operator applies patch `p` at hour five. Stopping there leaves the case on **HOLD**. The auditor observes the restored catalog at hour six and records `lesson-01` at hour seven.

```mermaid
flowchart TD
    C["Catalog claim"] --> A("Valid history through Apply?")
    G["Grant and roles"] --> A
    A -->|No| H["HOLD"]
    A -->|Yes| I("Did the auditor own the case at any point through Verify?")
    I -->|Yes| H
    I -->|No| V("Independent observation and lesson?")
    V -->|Missing or invalid| H
    V -->|Valid| D["Check drift for REVIEW or CLOSED"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class C,G input
    class A,I,V check
    class H flag
    class D pass
    linkStyle default stroke:#436752,stroke-width:2px
```

Suppose the curator hands the case to the auditor during Review and takes it back at Patch. The auditor still owned the case. The [ownership tests](../tests/test_advisory.py) show why that replay returns **HOLD**, even after the handoff is reversed.

The [grant](../public_demo/world.ttl) assigns three distinct roles. The [replay](../public_demo/replay.py) checks the backup, authority window and patch references. The auditor's source family must differ from every source family used through Apply. The [regression tests](../tests/test_reconciliation.py) show why renaming a reused source still yields **HOLD**.

For a valid history, the replay compares intent, owner and basis with the original claim. If at least two differ on any one record, the case goes to **REVIEW**. Otherwise the case is **CLOSED**. The replay cannot authorize a change.

## What would lock VINCULUM 0.8.2?

**The external lock verdict is pending.** The [release record](../v82_RELEASE.json) still says `candidate`. The [acceptance standard](../v82_ACCEPTANCE.md) requires an external verdict tied to the exact final ZIP.

```mermaid
flowchart TD
    B["Preserve 0.8.0 and retain rerun results"] --> E{"Required evidence complete?"}
    T["Pass source and isolated wheel tests"] --> E
    G["Pass authority and containment checks"] --> E
    M["Match Python files and verify hash lists"] --> E
    E -->|No| C["Remain a candidate"]
    E -->|Yes| V{"External lock verdict records final ZIP SHA-256?"}
    V -->|No or pending| C
    V -->|Approved| L["Eligible for lock"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class B,T,G,M input
    class E,V check
    class C flag
    class L pass
    linkStyle default stroke:#436752,stroke-width:2px
```

The [validation report](../v82_VALIDATION.md) records 485 passes and one optional skip in each suite. All ten authority and containment checks passed. Probe `H3` remains on hold because an unset `auditor_model` can permit self-review. Probe `H4` skipped the excluded legacy bridge.

The [starter distribution pause](../starter/README.md) concerns a separate Windows alert. It requires investigation and explicit maintainer clearance regardless of the VINCULUM verdict.
