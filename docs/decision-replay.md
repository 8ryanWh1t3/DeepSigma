# How a decision closes

[Home](../README.md) · [Repository map](README.md) · [Coherence Index](coherence.md)

An operator changes the catalog at hour five. A separate observer checks the result at hour six. At hour seven the observer records a lesson. Without those final records, the [example](../public_demo/episode.json) stays on hold.

## The 3×3 architecture

Read across a row to follow one layer. Read down a column to see how one responsibility uses all three layers.

| Layer | ODIN27 · Authority | OAK · Memory | AARC · Verification |
|---|---|---|---|
| [Activity · CERPA JSON](../public_demo/episode.json) | Record acceptance, backup and time limits | Capture the claim and each change | Identify the patch, actors, source families, observation and lesson |
| [Structure · World model TTL](../public_demo/world.ttl) | Bind the episode to a decision, policy and grant | Fix the original intent, owner and evidence basis | Assign distinct approver, applier and verifier roles |
| [Physics · Python](../public_demo/replay.py) | Match the case and validate the grant, roles and clock fields | Link receipts and compare each state with the previous and original states | Check event order, deadlines, authority at each event and independent observation |

CERPA means **Claim, Event, Review, Patch, Apply**. This replay records approval between Patch and Apply. It then requires verification and a lesson. The history is an input. The program cannot approve a change or execute it.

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

## Try all three outcomes

After the [quick start](../README.md#run-the-replay), run `python -m public_demo` for all three cases. Add `--json` to see the [advisory fields](design-status.md) and the full receipt history. To inspect the changes in code, try this example from the repository root. Each call to `example()` loads a fresh copy of the fixture.

```python
from public_demo.replay import example, replay

original = example()
assert replay(original)["status"] == "CLOSED"

unverified = example()
del unverified["events"][6]["observed"]
assert replay(unverified)["status"] == "HOLD"

drift = example()
drift["events"][2].update(intent="reindex", owner="curator", basis="ticket")
drift["events"][3].update(intent="restore catalog", owner="curator", basis="inventory")
result = replay(drift)
assert result["status"] == "REVIEW"
assert [r["displacement"] for r in result["receipts"][:4]] == [0, 1, 2, 0]
assert all(replay(case)["authorizes_apply"] is False
           for case in (original, unverified, drift))
```

See the [regression tests](../tests/test_reconciliation.py) for conflicting acceptance, revoked authority and reused evidence. The [Coherence Index](coherence.md) uses a separate set of measurements across decisions.
