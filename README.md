# Deep Sigma

**Can you show why a decision was made, who had authority and whether the change worked?** Deep Sigma connects a decision to its evidence and keeps the history available for review.

[Repository map](docs/README.md) · [3×3 architecture](docs/decision-replay.md) · [Coherence Index](docs/coherence.md) · [Public sync](PUBLIC_SYNC.md)

## Follow one decision

A curator reports a catalog problem. An operator applies a correction. Should the case close? In this [synthetic example](public_demo/episode.json), an independent observer must confirm the result and record the lesson. The replay also checks whether the original intent, owner or evidence basis changed along the way.

```mermaid
flowchart TD
    A["Activity · CERPA JSON"] --> P["Physics · Python checks"]
    S["Structure · World model TTL"] --> P
    P --> H["HOLD · Evidence gap"]
    P --> R["REVIEW · Drift"]
    P --> C["CLOSED · Verified"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,S input
    class P check
    class H,R flag
    class C pass
    linkStyle default stroke:#436752,stroke-width:2px
```

[Activity](public_demo/episode.json) records what happened. [Structure](public_demo/world.ttl) identifies the original claim and the roles allowed to act. [Physics](public_demo/replay.py) checks that history against the rules. The [3×3 guide](docs/decision-replay.md) shows how ODIN27, OAK and AARC use each layer.

## Run the replay

From the repository root, use a virtual environment with Python 3.11 or newer.

```sh
python -m pip install rdflib==7.6.0
python -m public_demo.replay
```

The example returns `CLOSED`, eight receipts and `authorizes_apply: false`. It reads a recorded history and issues no commands. [Try two changes](docs/decision-replay.md#try-all-three-outcomes) to reproduce `HOLD` and `REVIEW`.

## Choose a starting point

| I want to… | Start here |
|---|---|
| Inspect a decision or verify a correction | [Replay and evidence checks](docs/decision-replay.md) |
| Measure coherence across decisions | [Eight dimensions and a worked score](docs/coherence.md) |
| Find a Python library, ontology, demo or older build | [Component map](docs/README.md) |
| Check a proposed change | [Test runner](tools/verify.py) and [public baseline](public-baseline.json) |

## Verify a checkout

Use Python 3.11 or newer and Node.js 22 or newer. Run these commands from the repository root.

```sh
python -m pip install -r tools/requirements-test.txt
python tools/public_sync.py check
python tools/verify.py
```

[GitHub Actions](.github/workflows/verify.yml) also runs the Linux filesystem tests. Follow the [sync checklist](PUBLIC_SYNC.md) when changing a component. The [component notices](docs/README.md#component-notices) describe the different terms that apply across this repository.

