# Deep Sigma

**Can you show why a decision was made, who had authority and whether the change worked?** Deep Sigma connects a decision to its evidence and keeps the history available for review.

[Inspect a decision](#read-the-replay) · [Understand the 3×3](docs/decision-replay.md) · [Verify a build](#verify-a-checkout)

[Diagram guide](docs/diagrams.md) · [Component catalog](docs/components.md) · [Repository map](docs/README.md) · [Design review through 1.66](docs/design-status.md) · [Public sync](PUBLIC_SYNC.md)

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

## Read the replay

**[Starter distribution is paused](starter/README.md).** Windows flagged the earlier ZIP during verification. Do not download or run that archive while the alert is under review.

Follow the [claim through independent verification](docs/evidence.md#what-closes-the-catalog-case) to see why a complete [event list](public_demo/episode.json) can still leave a case on hold.

| Result | What changed? |
|---|---|
| **CLOSED** | An independent observer confirmed the correction and recorded the lesson. |
| **HOLD** | All eight records remain, but the observation is missing. |
| **REVIEW** | Two attributes diverged from the claim. The warning survives a later return to baseline. |

The [advisory](docs/design-status.md) can prompt a review. It cannot authorize a change. A separate [CI8 example](docs/coherence.md) measures **84.5 out of 100** with all eight inputs and withholds the total when patch latency is missing.

**Can a two-minute review wait?** Try the [museum queue](docs/loan-queue.md). A lamp fits ahead of either urgent loan on its own. Put both urgent loans on the calendar and the lamp must go last.

**Can two curators finish in five minutes?** Follow a [bowl and tile loan](docs/loan-handoff.md) through a corrected report, parallel reviews and a grant revoked as one review ends.

**Can the museum submit both loans on time?** Move one [source confirmation](docs/loan-sources.md) two minutes later. The work still costs eleven staff minutes, but the preparation desk misses its cutoff.

**Can four free minutes still be too short?** Move the vase booking and watch [Ari’s last opening](docs/loan-windows.md) split in two. The bowl still needs four consecutive minutes. Then [compare two glazes under one lamp](docs/loan-pair.md) and see why both curators need the same four minutes.

**Can a canceled request still change the decision?** In a [syntopical reading of three museum notes](docs/loan-reading.md), the courier reports a split in the bowl’s rim as the review ends. Compare the source words and receipt times. Then [move the checks ahead of submission](docs/loan-preflight.md) and see how Ari protects the only four minutes left under the lamp.

## Verify a checkout

Use Python 3.11 or newer and Node.js 22 or newer. Run these commands from the repository root.

```sh
python -m pip install -r tools/requirements-test.txt
python tools/component_catalog.py check
python tools/diagrams.py check
python tools/public_sync.py check
python tools/verify.py
```

[GitHub Actions](.github/workflows/verify.yml) checks [five packages against both source and installed wheels](docs/build-checks.md) and runs the Linux filesystem cases. Follow the [sync checklist](PUBLIC_SYNC.md) when changing a component. The [component notices](docs/README.md#component-notices) describe the different terms that apply across this repository.

