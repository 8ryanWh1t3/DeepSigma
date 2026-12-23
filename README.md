# Deep Sigma

**Can you show why a decision was made, who had authority and whether the change worked?** Deep Sigma connects a decision to its evidence and keeps the history available for review.

[Run a decision](#run-the-replay) · [Understand the 3×3](docs/decision-replay.md) · [Verify a build](#verify-a-checkout)

[Repository map](docs/README.md) · [Design status](docs/design-status.md) · [Public sync](PUBLIC_SYNC.md)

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

**[Download the starter ZIP](starter/deep-sigma-starter.zip?raw=true)** · [SHA-256](starter/deep-sigma-starter.zip.sha256?raw=true) · [Windows, macOS and Linux instructions](starter/README.md)

The starter contains the synthetic cases and their source. Use Python 3.11 or later. Dependencies install separately. If you already have a checkout, run these commands in a virtual environment at the repository root.

```sh
python -m pip install -r starter/requirements.txt
python -m public_demo
```

| Result | What changed? |
|---|---|
| **CLOSED** | An independent observer confirmed the correction and recorded the lesson. |
| **HOLD** | All eight records remain, but the observation is missing. |
| **REVIEW** | Two attributes diverged from the claim. The warning survives a later return to baseline. |

Run `python -m public_demo --json` to inspect the receipts or `python -m public_demo.replay` for the original case. The [advisory](docs/design-status.md) can prompt a review. It cannot authorize a change.

For a separate organizational example, run `python -m public_demo ci8`. The result is **84.5 out of 100** with all eight measurements and **WITHHELD** when patch latency is missing.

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
python tools/starter.py check
python tools/public_sync.py check
python tools/verify.py
```

[GitHub Actions](.github/workflows/verify.yml) installs the ZIP in a fresh environment and runs the Linux filesystem tests. Follow the [sync checklist](PUBLIC_SYNC.md) when changing a component. The [component notices](docs/README.md#component-notices) describe the different terms that apply across this repository.

